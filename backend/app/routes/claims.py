from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.claim import ClaimCreate, ClaimResponse, ClaimCreationResult
from app.services.claim_service import create_claim, get_claim_by_claim_id, get_claims_by_farmer_id
from app.services.farmer_service import get_farmer_by_farmer_id
from app.dependencies import get_optional_current_user, verify_claim_ownership
from app.models.user import User

router = APIRouter(prefix="", tags=["Claims"])

@router.post("/claims", response_model=ClaimCreationResult, status_code=status.HTTP_201_CREATED)
def create_claim_endpoint(
    claim_in: ClaimCreate,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    if user and user.role.upper() == "FARMER":
        if user.farmer_id and user.farmer_id != claim_in.farmerId:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="FORBIDDEN: You cannot submit a claim for another farmer."
            )
    claim = create_claim(db, claim_in)
    return ClaimCreationResult(
        success=True,
        claimId=claim.claim_id,
        status=claim.status
    )

@router.get("/claims/{claim_id}", response_model=ClaimResponse)
def get_claim_endpoint(
    claim_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    if user:
        verify_claim_ownership(claim_id, db, user)
    claim = get_claim_by_claim_id(db, claim_id)
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID '{claim_id}' not found."
        )
    return claim

@router.get("/farmers/{farmer_id}/claims", response_model=List[ClaimResponse])
def get_farmer_claims_endpoint(
    farmer_id: str,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    if user and user.role.upper() == "FARMER":
        if user.farmer_id and user.farmer_id != farmer_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="FORBIDDEN: You cannot view another farmer's claims."
            )
    farmer = get_farmer_by_farmer_id(db, farmer_id)
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmer with ID '{farmer_id}' not found."
        )
    return get_claims_by_farmer_id(db, farmer_id)
