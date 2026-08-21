from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.claim import Claim
from app.models.insurance_policy import InsurancePolicy
from app.schemas.payout import (
    OfficerVerificationCreate,
    OfficerVerificationResponse,
    PayoutCalculationResponse,
    PayoutApprovalRequest,
    ClaimAuditEventResponse
)
from app.services.payout_service import (
    save_officer_verification,
    get_officer_verification,
    calculate_payout,
    get_payout_calculation,
    approve_payout,
    get_claim_audit_events
)
from app.dependencies import get_optional_current_user, verify_claim_ownership
from app.models.user import User

router = APIRouter(prefix="/claims/{claim_id}", tags=["Claim Verification & Payout Engine"])

def _check_payout_permission(db: Session, claim_id: str, user: Optional[User], allowed_roles: list):
    if user:
        if user.role.upper() not in [r.upper() for r in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"FORBIDDEN: Requires role in {allowed_roles}. Current role: '{user.role}'."
            )
        verify_claim_ownership(claim_id, db, user)

@router.post("/verification", response_model=OfficerVerificationResponse, status_code=status.HTTP_200_OK)
def record_officer_verification_endpoint(
    claim_id: str,
    verification_in: OfficerVerificationCreate,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    return save_officer_verification(db, claim_id, verification_in)

@router.get("/verification", response_model=OfficerVerificationResponse)
def get_officer_verification_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["FARMER", "OFFICER", "ADMIN"])
    ver = get_officer_verification(db, claim_id)
    if not ver:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No officer verification record found for claim '{claim_id}'.")
    return ver

@router.post("/payout/calculate", response_model=PayoutCalculationResponse, status_code=status.HTTP_200_OK)
def calculate_payout_endpoint(
    claim_id: str,
    policy_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    return calculate_payout(db, claim_id, policy_id=policy_id)

@router.get("/payout", response_model=PayoutCalculationResponse)
def get_payout_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["FARMER", "OFFICER", "ADMIN"])
    calc = get_payout_calculation(db, claim_id)
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No payout calculation record found for claim '{claim_id}'.")
    return calc

@router.post("/payout/approve", response_model=PayoutCalculationResponse, status_code=status.HTTP_200_OK)
def approve_payout_endpoint(
    claim_id: str,
    approval_in: Optional[PayoutApprovalRequest] = None,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    officer_id = approval_in.officerId if approval_in else (user.user_id if user else "OFFICER-AP-001")
    remarks = approval_in.approvalRemarks if approval_in else None
    return approve_payout(db, claim_id, officer_id=officer_id, remarks=remarks)

@router.get("/audit-trail", response_model=List[ClaimAuditEventResponse])
def get_audit_trail_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payout_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    return get_claim_audit_events(db, claim_id)
