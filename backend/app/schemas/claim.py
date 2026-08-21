from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field, field_validator
from app.schemas.farmer import FarmerResponse

SUPPORTED_CROPS = ["Paddy", "Cotton", "Chilli", "Maize", "Groundnut"]
SUPPORTED_DAMAGE_TYPES = ["Flood", "Drought", "Cyclone", "Pest", "Other"]
VALID_STATUSES = [
    "REGISTERED",
    "UNDER_REVIEW",
    "SATELLITE_ANALYSIS",
    "DRONE_VERIFICATION",
    "OFFICER_REVIEW",
    "APPROVED",
    "REJECTED"
]

class ClaimCreate(BaseModel):
    farmerId: str = Field(..., example="FAR-2026-000001")
    surveyNumber: str = Field(..., min_length=1, max_length=100, example="123/4")
    crop: str = Field(..., example="Paddy")
    cultivatedAreaAcres: float = Field(..., gt=0, example=5.2)
    damageType: str = Field(..., example="Flood")
    damageDate: str = Field(..., example="2026-08-10")
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    @field_validator("crop")
    def validate_crop(cls, v):
        title_v = v.strip().title()
        if title_v not in SUPPORTED_CROPS:
            raise ValueError(f"Crop must be one of: {', '.join(SUPPORTED_CROPS)}")
        return title_v

    @field_validator("damageType")
    def validate_damage_type(cls, v):
        title_v = v.strip().title()
        if title_v not in SUPPORTED_DAMAGE_TYPES:
            raise ValueError(f"Damage type must be one of: {', '.join(SUPPORTED_DAMAGE_TYPES)}")
        return title_v

class ClaimStatusUpdate(BaseModel):
    status: str

    @field_validator("status")
    def validate_status(cls, v):
        upper_v = v.strip().upper()
        if upper_v not in VALID_STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(VALID_STATUSES)}")
        return upper_v

class ClaimResponse(BaseModel):
    id: int
    claim_id: str
    farmer_id: str
    survey_number: str
    crop: str
    cultivated_area_acres: float
    damage_type: str
    damage_date: str
    status: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    farmer: Optional[FarmerResponse] = None

    class Config:
        from_attributes = True

class ClaimCreationResult(BaseModel):
    success: bool
    claimId: str
    status: str
