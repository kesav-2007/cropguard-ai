from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, Query, Response, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.config import settings
from app.schemas.ivr import IVRInputRequest, IVRResponse
from app.services.ivr_service import (
    process_ivr_input,
    initiate_farmer_call,
    get_twiml_for_claim,
    mask_phone_number
)

router = APIRouter(prefix="/ivr", tags=["IVR Voice Call & Telephony"])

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

@router.post("/call/{claim_id}")
def initiate_call_endpoint(claim_id: str, db: Session = Depends(get_db)):
    """Initiates an automated PSTN voice call to the farmer for the specified claim."""
    return initiate_farmer_call(db, claim_id)

@router.post("/voice")
@router.get("/voice")
def twilio_voice_webhook(claimId: Optional[str] = Query(None), db: Session = Depends(get_db)):
    """Twilio TwiML Webhook endpoint. Returns TwiML XML speech payload."""
    if not claimId:
        claimId = "CLM-2026-000003"
    twiml_xml = get_twiml_for_claim(db, claimId)
    return Response(content=twiml_xml, media_type="application/xml")

@router.get("/call/{claim_id}/status")
def get_call_status_endpoint(claim_id: str, db: Session = Depends(get_db)):
    """Retrieves call status details for a given claim ID."""
    from app.models.claim import Claim
    from app.models.farmer import Farmer

    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    return {
        "claimId": claim.claim_id,
        "farmerId": claim.farmer_id,
        "farmerName": farmer.name if farmer else "N/A",
        "maskedPhone": mask_phone_number(farmer.phone) if (farmer and farmer.phone) else "N/A",
        "claimStatus": claim.status,
        "twilioConfigured": settings.twilio_configured
    }

@router.get("/health")
def ivr_health_check():
    """IVR voice service status check."""
    return {
        "status": "ok",
        "service": "crop-insurance-ivr-voice",
        "twilio_configured": settings.twilio_configured,
        "backend_public_url": settings.BACKEND_PUBLIC_URL or "https://cropguard-ai.onrender.com"
    }
