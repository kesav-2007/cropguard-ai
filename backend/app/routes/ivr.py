from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.ivr import IVRInputRequest, IVRResponse
from app.services.ivr_service import process_ivr_input

router = APIRouter(prefix="/ivr", tags=["IVR Simulation"])

@router.post("/session", response_model=IVRResponse)
def handle_ivr_session(request: IVRInputRequest, db: Session = Depends(get_db)):
    result = process_ivr_input(
        db=db,
        phone=request.phone,
        user_input=request.input,
        session_id=request.sessionId,
        lang=request.language or "en"
    )
    return IVRResponse(
        sessionId=result["sessionId"],
        sessionState=result["sessionState"],
        message=result["message"],
        data=result.get("data")
    )
