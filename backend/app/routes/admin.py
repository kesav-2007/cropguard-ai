import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import require_role
from app.models.user import User
from app.models.payment_transaction import PaymentTransaction
from app.models.claim_audit_event import ClaimAuditEvent
from app.schemas.auth import UserRegisterRequest, UserResponse
from app.services.auth_service import register_user

router = APIRouter(prefix="/admin", tags=["Phase 6 Admin Security"])

@router.get("/users", response_model=List[UserResponse])
def list_users_endpoint(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("ADMIN"))
):
    users = db.query(User).order_by(User.created_at.desc()).all()
    return [
        UserResponse(
            userId=u.user_id,
            name=u.name,
            phone=u.phone,
            email=u.email,
            role=u.role,
            farmerId=u.farmer_id,
            isActive=u.is_active,
            createdAt=u.created_at
        ) for u in users
    ]

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_managed_user_endpoint(
    body: UserRegisterRequest,
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("ADMIN"))
):
    user = register_user(db, body)
    return UserResponse(
        userId=user.user_id,
        name=user.name,
        phone=user.phone,
        email=user.email,
        role=user.role,
        farmerId=user.farmer_id,
        isActive=user.is_active,
        createdAt=user.created_at
    )

@router.get("/payments")
def list_all_payments_endpoint(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("ADMIN"))
):
    payments = db.query(PaymentTransaction).order_by(PaymentTransaction.created_at.desc()).all()
    return [
        {
            "paymentId": p.payment_id,
            "transactionId": p.payment_id,
            "claimId": p.claim_id,
            "farmerId": p.farmer_id,
            "amount": p.amount,
            "currency": p.currency,
            "status": p.status,
            "paymentMethod": p.payment_method,
            "paymentProvider": p.payment_provider,
            "transactionReference": p.transaction_reference,
            "initiatedAt": p.initiated_at,
            "processedAt": p.processed_at,
            "failureReason": p.failure_reason,
            "createdAt": p.created_at
        } for p in payments
    ]

@router.get("/audit-logs")
def list_global_audit_logs_endpoint(
    db: Session = Depends(get_db),
    admin_user: User = Depends(require_role("ADMIN"))
):
    logs = db.query(ClaimAuditEvent).order_by(ClaimAuditEvent.created_at.desc()).all()
    res = []
    for log in logs:
        det = {}
        if log.details_json:
            try:
                det = json.loads(log.details_json)
            except Exception:
                det = {"raw": log.details_json}
        res.append({
            "eventId": log.id,
            "claimId": log.claim_id,
            "actorId": log.actor_id,
            "actorRole": log.actor_role,
            "action": log.action,
            "previousStatus": log.previous_status,
            "newStatus": log.new_status,
            "calculationVersion": log.calculation_version,
            "details": det,
            "timestamp": log.created_at
        })
    return res
