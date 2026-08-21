from datetime import datetime
from pydantic import BaseModel, Field

class SMSSendRequest(BaseModel):
    phone: str = Field(..., example="9876543210")
    message: str = Field(..., example="Your claim CLM-2026-000001 has been registered.")

class SMSSendResponse(BaseModel):
    success: bool
    status: str = "SIMULATED"

class SMSMessageResponse(BaseModel):
    id: int
    phone: str
    message: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
