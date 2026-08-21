from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.payment import (
    PaymentCreateRequest,
    PaymentResponse,
    PaymentProcessResponse
)
from app.services.payment_service import (
    create_payment,
    initiate_payment,
    process_payment,
    get_payment,
    get_claim_payment,
    retry_failed_payment,
    cancel_payment
)
from app.services.report_service import generate_payment_receipt_pdf
from app.dependencies import get_optional_current_user, verify_claim_ownership
from app.models.user import User

router = APIRouter(prefix="", tags=["Phase 6 Payment Workflow"])

def _check_payment_permission(db: Session, claim_id: str, user: Optional[User], allowed_roles: list):
    if user:
        if user.role.upper() not in [r.upper() for r in allowed_roles]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"FORBIDDEN: Requires role in {allowed_roles}. Current role: '{user.role}'."
            )
        verify_claim_ownership(claim_id, db, user)

@router.post("/claims/{claim_id}/payment/initiate", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def initiate_claim_payment_endpoint(
    claim_id: str,
    body: Optional[PaymentCreateRequest] = None,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    method = body.paymentMethod if body and body.paymentMethod else "SIMULATED_DIRECT_BENEFIT_TRANSFER"
    actor_id = user.user_id if user else "OFFICER_PORTAL"
    actor_role = user.role if user else "OFFICER"
    return initiate_payment(db, claim_id, payment_method=method, actor_id=actor_id, actor_role=actor_role)

@router.post("/claims/{claim_id}/payment/create", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
def create_claim_payment_endpoint(
    claim_id: str,
    body: Optional[PaymentCreateRequest] = None,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["OFFICER", "ADMIN"])
    method = body.paymentMethod if body and body.paymentMethod else "SIMULATED_DIRECT_BENEFIT_TRANSFER"
    actor_id = user.user_id if user else "OFFICER_PORTAL"
    actor_role = user.role if user else "OFFICER"
    return create_payment(db, claim_id, payment_method=method, actor_id=actor_id, actor_role=actor_role)

@router.post("/claims/{claim_id}/payment/process", response_model=PaymentProcessResponse, status_code=status.HTTP_200_OK)
def process_claim_payment_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["ADMIN", "OFFICER"])
    actor_id = user.user_id if user else "SYSTEM_PAYMENT_ENGINE"
    actor_role = user.role if user else "ADMIN"
    pay = process_payment(db, claim_id, actor_id=actor_id, actor_role=actor_role)
    return PaymentProcessResponse(
        paymentId=pay.payment_id,
        claimId=pay.claim_id,
        amount=pay.amount,
        currency=pay.currency,
        status=pay.status,
        transactionReference=pay.transaction_reference,
        processedAt=pay.processed_at
    )

@router.get("/claims/{claim_id}/payment", response_model=PaymentResponse)
def get_claim_payment_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["FARMER", "OFFICER", "ADMIN"])
    pay = get_claim_payment(db, claim_id)
    if not pay:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No payment record found for claim '{claim_id}'.")
    return pay

@router.get("/payments/{payment_id}", response_model=PaymentResponse)
def get_payment_details_endpoint(
    payment_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    pay = get_payment(db, payment_id)
    if not pay:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Payment ID '{payment_id}' not found.")
    if user:
        _check_payment_permission(db, pay.claim_id, user, ["FARMER", "OFFICER", "ADMIN"])
    return pay

@router.post("/payments/{payment_id}/retry", response_model=PaymentProcessResponse)
def retry_payment_endpoint(
    payment_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    pay_obj = get_payment(db, payment_id)
    if pay_obj:
        _check_payment_permission(db, pay_obj.claim_id, user, ["ADMIN", "OFFICER"])
    actor_id = user.user_id if user else "OFFICER_PORTAL"
    actor_role = user.role if user else "OFFICER"
    pay = retry_failed_payment(db, payment_id, actor_id=actor_id, actor_role=actor_role)
    return PaymentProcessResponse(
        paymentId=pay.payment_id,
        claimId=pay.claim_id,
        amount=pay.amount,
        currency=pay.currency,
        status=pay.status,
        transactionReference=pay.transaction_reference,
        processedAt=pay.processed_at
    )

@router.post("/claims/{claim_id}/payment/cancel", response_model=PaymentResponse)
def cancel_claim_payment_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["ADMIN"])
    pay = get_claim_payment(db, claim_id)
    if not pay:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No payment found for claim '{claim_id}'.")
    actor_id = user.user_id if user else "ADMIN_PORTAL"
    actor_role = user.role if user else "ADMIN"
    return cancel_payment(db, pay.payment_id, actor_id=actor_id, actor_role=actor_role)

@router.post("/payments/{payment_id}/cancel", response_model=PaymentResponse)
def cancel_payment_endpoint(
    payment_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    pay_obj = get_payment(db, payment_id)
    if pay_obj:
        _check_payment_permission(db, pay_obj.claim_id, user, ["ADMIN"])
    actor_id = user.user_id if user else "ADMIN_PORTAL"
    actor_role = user.role if user else "ADMIN"
    return cancel_payment(db, payment_id, actor_id=actor_id, actor_role=actor_role)

@router.get("/claims/{claim_id}/payment/receipt", tags=["Reports"])
def download_payment_receipt_pdf_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_payment_permission(db, claim_id, user, ["FARMER", "OFFICER", "ADMIN"])
    try:
        pdf_bytes = generate_payment_receipt_pdf(db, claim_id)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="Payment_Receipt_{claim_id}.pdf"'
            }
        )
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err))
    except Exception as err:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Receipt generation error: {str(err)}")
