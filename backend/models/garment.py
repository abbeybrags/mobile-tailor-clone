from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class PyObjectId(ObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid objectid")
        return ObjectId(v)

    @classmethod
    def __modify_schema__(cls, field_schema):
        field_schema.update(type="string")

class GarmentBase(BaseModel):
    name: str = Field(..., description="Name of the garment")
    description: Optional[str] = Field(None, description="Description of the garment")
    category: str = Field(..., description="Category (shirt, pants, dress, etc.)")
    price: float = Field(..., description="Price of the garment")
    image_url: str = Field(..., description="URL of the garment image")
    sizes: List[str] = Field(..., description="Available sizes")
    colors: List[str] = Field(..., description="Available colors")
    fabric_type: str = Field(..., description="Type of fabric")
    care_instructions: Optional[str] = Field(None, description="Care instructions")

class GarmentCreate(GarmentBase):
    pass

class Garment(GarmentBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    created_at: datetime
    updated_at: datetime

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class GarmentResponse(GarmentBase):
    id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        json_encoders = {ObjectId: str}
