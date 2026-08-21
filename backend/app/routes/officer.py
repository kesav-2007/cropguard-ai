from typing import List, Optional, Dict
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.claim import ClaimResponse, ClaimStatusUpdate
from app.services.claim_service import list_claims, update_claim_status, get_claim_stats, get_claim_by_claim_id
from app.dependencies import get_optional_current_user
from app.models.user import User

router = APIRouter(prefix="", tags=["Officer Dashboard"])

def _check_officer_permission(user: Optional[User]):
    if user:
        if user.role.upper() not in ["OFFICER", "ADMIN"]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"FORBIDDEN: Requires OFFICER or ADMIN role. Current role: '{user.role}'."
            )

@router.get("/officer/claims", response_model=List[ClaimResponse])
def get_officer_claims_endpoint(
    status: Optional[str] = Query(None, description="Filter by status"),
    crop: Optional[str] = Query(None, description="Filter by crop"),
    district: Optional[str] = Query(None, description="Filter by district"),
    search: Optional[str] = Query(None, description="Search term"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_officer_permission(user)
    return list_claims(
        db,
        status_filter=status,
        crop_filter=crop,
        district_filter=district,
        search_query=search,
        skip=skip,
        limit=limit
    )

@router.get("/officer/stats", response_model=Dict[str, int])
def get_officer_stats_endpoint(
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_officer_permission(user)
    return get_claim_stats(db)

@router.patch("/claims/{claim_id}/status", response_model=ClaimResponse)
def update_claim_status_endpoint(
    claim_id: str,
    status_update: ClaimStatusUpdate,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user)
):
    _check_officer_permission(user)
    claim = get_claim_by_claim_id(db, claim_id)
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID '{claim_id}' not found."
        )
    return update_claim_status(db, claim_id, status_update.status)
