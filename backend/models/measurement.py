from pydantic import BaseModel, Field
from typing import Optional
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

class MeasurementBase(BaseModel):
    chest: float = Field(..., description="Chest measurement in cm")
    waist: float = Field(..., description="Waist measurement in cm")
    hips: float = Field(..., description="Hips measurement in cm")
    inseam: float = Field(..., description="Inseam measurement in cm")
    sleeve_length: float = Field(..., description="Sleeve length in cm")
    image_url: Optional[str] = Field(None, description="URL of the measurement image")

class MeasurementCreate(MeasurementBase):
    pass

class Measurement(MeasurementBase):
    id: PyObjectId = Field(default_factory=PyObjectId, alias="_id")
    user_id: PyObjectId
    created_at: datetime

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

class MeasurementResponse(MeasurementBase):
    id: str
    user_id: str
    created_at: datetime

    class Config:
        json_encoders = {ObjectId: str}
