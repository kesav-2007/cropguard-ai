import uuid
import datetime
from typing import Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.claim import Claim
from app.models.payout_calculation import PayoutCalculation
from app.models.payment_transaction import PaymentTransaction
from app.models.farmer import Farmer
from app.models.user import User
from app.services.payout_service import record_audit_event
from app.services.payment_processor import execute_simulated_payment
from app.services.sms_service import send_status_notification_sms

def generate_payment_id() -> str:
    return f"PAY-2026-{uuid.uuid4().hex[:6].upper()}"

def create_payment(
    db: Session,
    claim_id: str,
    payment_method: str = "SIMULATED_DIRECT_BENEFIT_TRANSFER",
    actor_id: str = "OFFICER_PORTAL",
    actor_role: str = "OFFICER"
) -> PaymentTransaction:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    # Idempotency Check: Check if payment already processed
    processed_payment = db.query(PaymentTransaction).filter(
        PaymentTransaction.claim_id == claim_id,
        PaymentTransaction.status == "PAYMENT_PROCESSED"
    ).first()
    if processed_payment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="PAYMENT_ALREADY_PROCESSED: Payment has already been processed for this claim."
        )

    # Check existing pending/processing payment
    existing_payment = db.query(PaymentTransaction).filter(
        PaymentTransaction.claim_id == claim_id,
        PaymentTransaction.status.in_(["PAYMENT_PENDING", "PAYMENT_INITIATED", "PAYMENT_PROCESSING"])
    ).first()
    if existing_payment:
        return existing_payment

    # Rule 1 & Rule 6: Claim must be officer approved
    if claim.status not in ["OFFICER_APPROVED", "APPROVED"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="CLAIM_NOT_ELIGIBLE_FOR_PAYMENT: Claim must be approved by an agricultural officer before initiating payment."
        )

    # Rule 2: Amount MUST come from Phase 5A Payout Calculation Engine
    calc = db.query(PayoutCalculation).filter(PayoutCalculation.claim_id == claim_id).first()
    if not calc or calc.calculation_status != "OFFICER_APPROVED":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Approved payout calculation record is required before creating payment."
        )

    amount = calc.estimated_payout
    # Rule 3: Amount cannot be <= 0
    if amount <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Payment amount must be greater than zero.")

    payment_id = generate_payment_id()
    payment = PaymentTransaction(
        payment_id=payment_id,
        claim_id=claim_id,
        farmer_id=claim.farmer_id,
        payout_calculation_id=calc.id,
        amount=amount,
        currency=calc.currency or "INR",
        status="PAYMENT_PENDING",
        payment_method=payment_method,
        payment_provider="MOCK_GATEWAY",
        initiated_at=datetime.datetime.utcnow()
    )
    db.add(payment)

    # Update claim status
    claim.status = "PAYMENT_PENDING"
    db.commit()
    db.refresh(payment)

    # Audit Events
    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action="PAYMENT_CREATED",
        previous_status="OFFICER_APPROVED",
        new_status="PAYMENT_PENDING",
        details={"payment_id": payment_id, "amount": amount, "currency": payment.currency}
    )

    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action="PAYMENT_INITIATED",
        previous_status="PAYMENT_PENDING",
        new_status="PAYMENT_INITIATED",
        details={"payment_id": payment_id, "amount": amount}
    )

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    if farmer:
        send_status_notification_sms(db, farmer.phone, claim_id, "PAYMENT_PENDING", payout_amount=amount)

    return payment

def initiate_payment(
    db: Session,
    claim_id: str,
    payment_method: str = "SIMULATED_DIRECT_BENEFIT_TRANSFER",
    actor_id: str = "OFFICER_PORTAL",
    actor_role: str = "OFFICER"
) -> PaymentTransaction:
    return create_payment(db, claim_id, payment_method=payment_method, actor_id=actor_id, actor_role=actor_role)

def process_payment(
    db: Session,
    claim_id: str,
    actor_id: str = "SYSTEM_PAYMENT_ENGINE",
    actor_role: str = "ADMIN"
) -> PaymentTransaction:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim '{claim_id}' not found.")

    payment = db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim_id).order_by(PaymentTransaction.created_at.desc()).first()
    if not payment:
        payment = create_payment(db, claim_id, actor_id=actor_id, actor_role=actor_role)

    if payment.status == "PAYMENT_PROCESSED":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="PAYMENT_ALREADY_PROCESSED: Payment has already been processed successfully.")

    if payment.status in ["CANCELLED"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cancelled payment cannot be processed.")

    # Transition to PROCESSING
    prev_status = payment.status
    payment.status = "PAYMENT_PROCESSING"
    claim.status = "PAYMENT_PROCESSING"
    db.commit()

    record_audit_event(
        db,
        claim_id=claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action="PAYMENT_PROCESSING",
        previous_status=prev_status,
        new_status="PAYMENT_PROCESSING",
        details={"payment_id": payment.payment_id, "amount": payment.amount}
    )

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    if farmer:
        send_status_notification_sms(db, farmer.phone, claim_id, "PAYMENT_PROCESSING", payout_amount=payment.amount)

    # Execute mock simulation
    sim_res = execute_simulated_payment(payment.payment_id, claim_id, payment.amount)

    if sim_res["success"]:
        payment.status = "PAYMENT_PROCESSED"
        payment.transaction_reference = sim_res["transaction_reference"]
        payment.provider_reference = sim_res["transaction_reference"]
        payment.processed_at = sim_res["processed_at"]
        claim.status = "PAYMENT_PROCESSED"
        db.commit()

        record_audit_event(
            db,
            claim_id=claim_id,
            actor_id=actor_id,
            actor_role=actor_role,
            action="PAYMENT_PROCESSED",
            previous_status="PAYMENT_PROCESSING",
            new_status="PAYMENT_PROCESSED",
            details={
                "payment_id": payment.payment_id,
                "amount": payment.amount,
                "transaction_reference": payment.transaction_reference,
                "provider": payment.payment_provider
            }
        )

        if farmer:
            msg = f"Crop Insurance Claim {claim_id} payment of Rs. {payment.amount:,.2f} has been processed via Demo Mock Gateway. Ref: {payment.transaction_reference}."
            from app.services.sms_service import send_simulated_sms
            send_simulated_sms(db, farmer.phone, msg)
    else:
        payment.status = "PAYMENT_FAILED"
        payment.failure_reason = sim_res["failure_reason"]
        claim.status = "PAYMENT_FAILED"
        db.commit()

        record_audit_event(
            db,
            claim_id=claim_id,
            actor_id=actor_id,
            actor_role=actor_role,
            action="PAYMENT_FAILED",
            previous_status="PAYMENT_PROCESSING",
            new_status="PAYMENT_FAILED",
            details={"payment_id": payment.payment_id, "failure_reason": payment.failure_reason}
        )

        if farmer:
            send_status_notification_sms(db, farmer.phone, claim_id, "PAYMENT_FAILED", payout_amount=payment.amount)

    return payment

def get_payment(db: Session, payment_id: str) -> Optional[PaymentTransaction]:
    return db.query(PaymentTransaction).filter(PaymentTransaction.payment_id == payment_id).first()

def get_claim_payment(db: Session, claim_id: str) -> Optional[PaymentTransaction]:
    return db.query(PaymentTransaction).filter(PaymentTransaction.claim_id == claim_id).order_by(PaymentTransaction.created_at.desc()).first()

def retry_failed_payment(db: Session, payment_id: str, actor_id: str = "OFFICER_PORTAL", actor_role: str = "OFFICER") -> PaymentTransaction:
    payment = get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Payment ID '{payment_id}' not found.")

    if payment.status != "PAYMENT_FAILED":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only failed payments can be retried.")

    payment.status = "PAYMENT_PENDING"
    payment.failure_reason = None
    db.commit()

    record_audit_event(
        db,
        claim_id=payment.claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action="PAYMENT_RETRY",
        previous_status="PAYMENT_FAILED",
        new_status="PAYMENT_PENDING",
        details={"payment_id": payment_id}
    )

    return process_payment(db, payment.claim_id, actor_id=actor_id, actor_role=actor_role)

def cancel_payment(db: Session, payment_id: str, actor_id: str = "ADMIN_PORTAL", actor_role: str = "ADMIN") -> PaymentTransaction:
    payment = get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Payment ID '{payment_id}' not found.")

    if payment.status in ["PAYMENT_PROCESSED"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Processed payments cannot be cancelled.")

    if payment.status == "CANCELLED":
        return payment

    prev_status = payment.status
    payment.status = "CANCELLED"
    db.commit()

    record_audit_event(
        db,
        claim_id=payment.claim_id,
        actor_id=actor_id,
        actor_role=actor_role,
        action="PAYMENT_CANCELLED",
        previous_status=prev_status,
        new_status="CANCELLED",
        details={"payment_id": payment_id}
    )

    return payment
