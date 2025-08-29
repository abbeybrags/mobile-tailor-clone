from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel
from typing import List, Optional
import os
import uuid
from datetime import datetime, timedelta
import httpx

from models.user import User, UserCreate, UserResponse, UserLogin
from models.measurement import Measurement, MeasurementCreate, MeasurementResponse
from models.garment import Garment, GarmentCreate, GarmentResponse
from database import get_database
from auth import get_current_user, create_access_token, verify_password, get_password_hash

app = FastAPI(
    title="Mobile Tailor API",
    description="API for virtual try-on and body measurement system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:19000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Database connection
@app.on_event("startup")
async def startup_db_client():
    app.mongodb_client = AsyncIOMotorClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017"))
    app.mongodb = app.mongodb_client.mobile_tailor

@app.on_event("shutdown")
async def shutdown_db_client():
    app.mongodb_client.close()

# Routes
@app.get("/")
async def root():
    return {"message": "Mobile Tailor API is running"}

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/api/register", response_model=UserResponse)
async def register_user(user: UserCreate, db=Depends(get_database)):
    existing_user = await db.users.find_one({"email": user.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    # Hash the password
    hashed_password = get_password_hash(user.password)
    
    user_dict = user.dict()
    user_dict["password"] = hashed_password
    user_dict["created_at"] = datetime.now()
    user_dict["updated_at"] = datetime.now()
    
    result = await db.users.insert_one(user_dict)
    created_user = await db.users.find_one({"_id": result.inserted_id})
    return UserResponse(**created_user)

@app.post("/api/login")
async def login_user(user: UserLogin, db=Depends(get_database)):
    # Find user by email
    db_user = await db.users.find_one({"email": user.email})
    if not db_user or not verify_password(user.password, db_user.get("password", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token = create_access_token(data={"sub": str(db_user["_id"])})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserResponse(**db_user)
    }

@app.get("/api/users/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    return current_user

@app.post("/api/measurements", response_model=MeasurementResponse)
async def create_measurement(
    measurement: MeasurementCreate,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    measurement_dict = measurement.dict()
    measurement_dict["user_id"] = current_user.id
    measurement_dict["created_at"] = datetime.now()
    
    result = await db.measurements.insert_one(measurement_dict)
    created_measurement = await db.measurements.find_one({"_id": result.inserted_id})
    return MeasurementResponse(**created_measurement)

@app.get("/api/measurements", response_model=List[MeasurementResponse])
async def get_user_measurements(
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    measurements = await db.measurements.find({"user_id": current_user.id}).to_list(100)
    return [MeasurementResponse(**measurement) for measurement in measurements]

@app.post("/api/process-measurement")
async def process_measurement_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    # Save uploaded file
    file_extension = file.filename.split(".")[-1]
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = f"uploads/{filename}"
    
    with open(file_path, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Call AI service for processing
    ai_service_url = os.getenv("AI_SERVICE_URL", "http://localhost:8001")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{ai_service_url}/api/process-image",
                files={"file": (filename, content, file.content_type)},
                data={"user_id": str(current_user.id)}
            )
            response.raise_for_status()
            result = response.json()
            
            # Save measurement to database
            measurement = MeasurementCreate(
                chest=result.get("chest", 0),
                waist=result.get("waist", 0),
                hips=result.get("hips", 0),
                inseam=result.get("inseam", 0),
                sleeve_length=result.get("sleeve_length", 0),
                image_url=f"/uploads/{filename}"
            )
            
            db = await get_database()
            measurement_dict = measurement.dict()
            measurement_dict["user_id"] = current_user.id
            measurement_dict["created_at"] = datetime.now()
            
            await db.measurements.insert_one(measurement_dict)
            
            return result
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

@app.get("/api/garments", response_model=List[GarmentResponse])
async def get_garments(db=Depends(get_database)):
    garments = await db.garments.find().to_list(100)
    return [GarmentResponse(**garment) for garment in garments]

@app.post("/api/garments", response_model=GarmentResponse)
async def create_garment(
    garment: GarmentCreate,
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    garment_dict = garment.dict()
    garment_dict["created_at"] = datetime.now()
    garment_dict["updated_at"] = datetime.now()
    
    result = await db.garments.insert_one(garment_dict)
    created_garment = await db.garments.find_one({"_id": result.inserted_id})
    return GarmentResponse(**created_garment)

@app.post("/api/try-on")
async def virtual_try_on(
    garment_id: str = Form(...),
    measurement_id: str = Form(...),
    current_user: User = Depends(get_current_user),
    db=Depends(get_database)
):
    # Get garment and measurement data
    garment = await db.garments.find_one({"_id": garment_id})
    measurement = await db.measurements.find_one({"_id": measurement_id, "user_id": current_user.id})
    
    if not garment:
        raise HTTPException(status_code=404, detail="Garment not found")
    if not measurement:
        raise HTTPException(status_code=404, detail="Measurement not found")
    
    # Call AI service for virtual try-on
    ai_service_url = os.getenv("AI_SERVICE_URL", "http://localhost:8001")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{ai_service_url}/api/try-on",
                json={
                    "garment_data": garment,
                    "measurement_data": measurement,
                    "user_id": str(current_user.id)
                }
            )
            response.raise_for_status()
            return response.json()
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI service error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
