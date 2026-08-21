import re
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class FarmerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, example="Ravi Kumar")
    phone: str = Field(..., example="9876543210")
    district: str = Field(..., min_length=2, max_length=100, example="Eluru")
    mandal: str = Field(..., min_length=2, max_length=100, example="Bhimadole")
    village: str = Field(..., min_length=2, max_length=100, example="Example Village")

    @field_validator("phone")
    def validate_phone(cls, v):
        clean_phone = re.sub(r"\D", "", v)
        if len(clean_phone) == 12 and clean_phone.startswith("91"):
            clean_phone = clean_phone[2:]
        if not re.match(r"^[6-9]\d{9}$", clean_phone):
            raise ValueError("Phone number must be a valid 10-digit Indian mobile number")
        return clean_phone

class FarmerResponse(BaseModel):
    id: int
    farmer_id: str
    name: str
    phone: str
    district: str
    mandal: str
    village: str
    created_at: datetime

    class Config:
        from_attributes = True

class FarmerRegistrationResult(BaseModel):
    success: bool
    farmerId: str
    message: str
