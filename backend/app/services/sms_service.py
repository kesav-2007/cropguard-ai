from typing import List
from sqlalchemy.orm import Session
from app.models.sms_message import SMSMessage

def send_simulated_sms(db: Session, phone: str, message: str) -> SMSMessage:
    sms = SMSMessage(
        phone=phone,
        message=message,
        status="SIMULATED"
    )
    db.add(sms)
    db.commit()
    db.refresh(sms)
    return sms

def generate_sms_template(status_key: str, claim_id: str, payout_amount: Optional[float] = None) -> str:
    p_str = f"Rs. {payout_amount:,.2f}" if payout_amount else "Rs. 73,125.00"
    
    templates = {
        "CLAIM_REGISTERED": f"Crop Insurance Claim {claim_id} registered successfully. Status: REGISTERED.",
        "UNDER_REVIEW": f"Your Crop Insurance Claim {claim_id} is currently under review.",
        "SATELLITE_ANALYSIS_COMPLETED": f"Satellite spectral & radar analysis completed for claim {claim_id}. Status: SATELLITE_ANALYSIS.",
        "DRONE_VERIFICATION_REQUESTED": f"High-resolution UAV drone verification requested for claim {claim_id}.",
        "OFFICER_VERIFICATION_COMPLETED": f"Officer field verification completed for claim {claim_id}.",
        "PAYOUT_CALCULATED": f"Payout calculated for claim {claim_id}. Estimated payout: {p_str}.",
        "CLAIM_APPROVED": f"Crop Insurance Claim {claim_id} has been approved. Estimated payout: {p_str}. Please contact your agricultural officer for further assistance.",
        "OFFICER_APPROVED": f"Crop Insurance Claim {claim_id} has been approved. Estimated payout: {p_str}. Please contact your agricultural officer for further assistance.",
        "APPROVED": f"Crop Insurance Claim {claim_id} has been approved. Estimated payout: {p_str}. Please contact your agricultural officer for further assistance.",
        "CLAIM_REJECTED": f"Crop Insurance Claim {claim_id} has been reviewed and rejected. Please contact your local agricultural officer for details.",
        "REJECTED": f"Crop Insurance Claim {claim_id} has been reviewed and rejected. Please contact your local agricultural officer for details.",
        "PAYMENT_PENDING": f"Payment disbursement pending for claim {claim_id}. Amount: {p_str}.",
        "PAYMENT_PROCESSED": f"Payment successfully processed for claim {claim_id}. Amount: {p_str}."
    }
    return templates.get(status_key, f"Status update for Crop Insurance Claim {claim_id}: {status_key}.")

def send_status_notification_sms(db: Session, phone: str, claim_id: str, new_status: str, payout_amount: Optional[float] = None) -> SMSMessage:
    msg_text = generate_sms_template(new_status, claim_id, payout_amount)
    return send_simulated_sms(db, phone, msg_text)

def get_sms_by_phone(db: Session, phone: str) -> List[SMSMessage]:
    return db.query(SMSMessage).filter(SMSMessage.phone == phone).order_by(SMSMessage.created_at.desc()).all()

def list_all_sms(db: Session, limit: int = 50) -> List[SMSMessage]:
    return db.query(SMSMessage).order_by(SMSMessage.created_at.desc()).limit(limit).all()
