from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.claim import Claim
from app.models.farmer import Farmer
from app.models.officer_verification import OfficerVerification
from app.models.payout_calculation import PayoutCalculation
from app.models.payment_transaction import PaymentTransaction
from app.services.report_service import build_pdf_report
from app.services.payout_service import record_audit_event
from app.dependencies import get_optional_current_user, verify_claim_ownership
from app.models.user import User

router = APIRouter(prefix="", tags=["Phase 5B & 6 Reports & Farmer Portal"])

STATUS_LABEL_MAP = {
    "REGISTERED": "Claim Registered",
    "UNDER_REVIEW": "Under Review",
    "SATELLITE_ANALYSIS": "Satellite Analysis Completed",
    "AI_ASSESSMENT": "AI Evidence Assessment",
    "OFFICER_REVIEW": "Officer Reviewing Evidence",
    "DRONE_VERIFICATION_REQUESTED": "Drone Verification Requested",
    "DRONE_IN_PROGRESS": "Drone Survey in Progress",
    "DRONE_EVIDENCE_UPLOADED": "Drone Imagery Uploaded",
    "DRONE_ANALYSIS": "Drone Analysis Completed",
    "COMBINED_EVIDENCE": "Combined Satellite & Drone Evidence",
    "FIELD_VERIFICATION": "Officer Field Verified",
    "PAYOUT_CALCULATED": "Payout Calculated",
    "PENDING_OFFICER_APPROVAL": "Pending Officer Approval",
    "OFFICER_APPROVED": "Claim Approved by Officer",
    "APPROVED": "Claim Approved",
    "REJECTED": "Claim Rejected",
    "PAYMENT_PENDING": "Payment Disbursement Pending",
    "PAYMENT_INITIATED": "Payment Initiated",
    "PAYMENT_PROCESSING": "Payment Processing",
    "PAYMENT_PROCESSED": "Payment Processed Successfully",
    "PAYMENT_FAILED": "Payment Failed"
}

@router.get("/claims/{claim_id}/report/pdf", tags=["Reports"])
def download_claim_report_pdf_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    if user:
        verify_claim_ownership(claim_id, db, user)

    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    try:
        pdf_bytes = build_pdf_report(db, claim_id)
        
        record_audit_event(
            db,
            claim_id=claim_id,
            actor_id=user.user_id if user else "FARMER_PORTAL",
            actor_role=user.role if user else "USER",
            action="FINAL_CLAIM_REPORT_GENERATED",
            new_status=claim.status,
            details={"format": "A4_PDF", "size_bytes": len(pdf_bytes)}
        )

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="Claim_Report_{claim_id}.pdf"'
            }
        )
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Report generation error: {str(err)}")

@router.get("/farmer/claims/{claim_id}/status", tags=["Farmer Portal"])
def get_farmer_claim_status_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
) -> Dict[str, Any]:
    if user:
        verify_claim_ownership(claim_id, db, user)

    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    ver = db.query(OfficerVerification).filter(OfficerVerification.claim_id == claim_id).first()
    payout = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()
    pay = db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim_id).order_by(PaymentTransaction.created_at.desc()).first()

    status_label = STATUS_LABEL_MAP.get(claim.status, claim.status.replace("_", " ").title())
    report_available = ver is not None or payout is not None or claim.status in ["APPROVED", "OFFICER_APPROVED", "REJECTED", "FIELD_VERIFICATION"]

    return {
        "claimId": claim.claim_id,
        "status": claim.status,
        "statusLabel": status_label,
        "farmerName": farmer.name if farmer else "N/A",
        "crop": claim.crop,
        "areaAcres": claim.cultivated_area_acres,
        "verifiedDamagePercent": ver.verified_damage_percent if ver else 0.0,
        "estimatedPayout": payout.estimated_payout if payout else 0.0,
        "currency": payout.currency if payout else "INR",
        "paymentStatus": pay.status if pay else None,
        "paymentId": pay.payment_id if pay else None,
        "paymentTransactionId": pay.payment_id if pay else None,
        "paymentAmount": pay.amount if pay else (payout.estimated_payout if payout else 0.0),
        "paymentCurrency": pay.currency if pay else "INR",
        "paymentProvider": pay.payment_provider if pay else "MOCK_GATEWAY",
        "transactionReference": pay.transaction_reference if pay else None,
        "paymentProcessedAt": pay.processed_at.isoformat() if (pay and pay.processed_at) else None,
        "lastUpdated": claim.updated_at.isoformat() if claim.updated_at else claim.created_at.isoformat(),
        "reportAvailable": report_available
    }
