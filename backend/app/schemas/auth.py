import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

class UserRegisterRequest(BaseModel):
    name: str = Field(..., example="Ravi Kumar")
    password: str = Field(..., example="SecurePassword123!")
    phone: Optional[str] = Field(None, example="9876543210")
    email: Optional[str] = Field(None, example="farmer@example.com")
    role: str = Field("FARMER", example="FARMER")  # FARMER, OFFICER, ADMIN
    
    # Farmer specific details if role == FARMER
    district: Optional[str] = Field(None, example="Eluru")
    mandal: Optional[str] = Field(None, example="Bhimadole")
    village: Optional[str] = Field(None, example="Pulla")
    farmerId: Optional[str] = Field(None, example="FAR-2026-000001")

class UserLoginRequest(BaseModel):
    username: str = Field(..., example="9876543210")  # can be phone, email, or user_id
    password: str = Field(..., example="SecurePassword123!")

class UserResponse(BaseModel):
    userId: str
    name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    role: str
    farmerId: Optional[str] = None
    isActive: bool
    createdAt: Optional[datetime.datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TokenResponse(BaseModel):
    accessToken: str
    tokenType: str = "bearer"
    user: UserResponse

    model_config = ConfigDict(from_attributes=True)
