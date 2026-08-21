from typing import Optional, Dict, Any
from pydantic import BaseModel, Field

class IVRInputRequest(BaseModel):
    phone: str = Field(..., example="9876543210")
    input: str = Field(..., example="1")
    sessionId: Optional[str] = None
    language: Optional[str] = "en"

class IVRResponse(BaseModel):
    sessionId: str
    sessionState: str
    message: str
    audioPrompt: Optional[str] = None
    nextExpectedInput: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
