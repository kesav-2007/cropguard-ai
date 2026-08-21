from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.sms import SMSSendRequest, SMSSendResponse, SMSMessageResponse
from app.services.sms_service import send_simulated_sms, get_sms_by_phone, list_all_sms

router = APIRouter(prefix="/sms", tags=["SMS Simulation"])

@router.post("/send", response_model=SMSSendResponse, status_code=status.HTTP_200_OK)
def send_sms_endpoint(request: SMSSendRequest, db: Session = Depends(get_db)):
    send_simulated_sms(db, request.phone, request.message)
    return SMSSendResponse(
        success=True,
        status="SIMULATED"
    )

@router.get("/{phone}", response_model=List[SMSMessageResponse])
def get_sms_history_endpoint(phone: str, db: Session = Depends(get_db)):
    return get_sms_by_phone(db, phone)

@router.get("", response_model=List[SMSMessageResponse])
def list_sms_endpoint(limit: int = 50, db: Session = Depends(get_db)):
    return list_all_sms(db, limit=limit)
