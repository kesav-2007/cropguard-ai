from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.payout import PolicyCreate, PolicyResponse
from app.services.policy_service import create_policy, list_policies, get_policy_by_id

router = APIRouter(prefix="/policies", tags=["Insurance Policies"])

@router.post("", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
def create_policy_endpoint(policy_in: PolicyCreate, db: Session = Depends(get_db)):
    return create_policy(db, policy_in)

@router.get("", response_model=List[PolicyResponse])
def list_policies_endpoint(active_only: bool = True, db: Session = Depends(get_db)):
    return list_policies(db, active_only=active_only)

@router.get("/{policy_id}", response_model=PolicyResponse)
def get_policy_endpoint(policy_id: int, db: Session = Depends(get_db)):
    policy = get_policy_by_id(db, policy_id)
    if not policy:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Insurance policy ID '{policy_id}' not found.")
    return policy
