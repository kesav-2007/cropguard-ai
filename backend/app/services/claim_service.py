from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from fastapi import HTTPException, status
from app.models.claim import Claim
from app.models.farmer import Farmer
from app.schemas.claim import ClaimCreate

def generate_claim_id(db: Session) -> str:
    current_year = 2026
    count = db.query(func.count(Claim.id)).scalar() or 0
    new_num = count + 1
    return f"CLM-{current_year}-{new_num:06d}"

def create_claim(db: Session, claim_in: ClaimCreate) -> Claim:
    # Verify farmer exists
    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim_in.farmerId).first()
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmer ID {claim_in.farmerId} not found."
        )

    claim_id = generate_claim_id(db)
    claim = Claim(
        claim_id=claim_id,
        farmer_id=claim_in.farmerId,
        survey_number=claim_in.surveyNumber.strip(),
        crop=claim_in.crop,
        cultivated_area_acres=claim_in.cultivatedAreaAcres,
        damage_type=claim_in.damageType,
        damage_date=claim_in.damageDate,
        status="REGISTERED",
        latitude=claim_in.latitude,
        longitude=claim_in.longitude
    )
    db.add(claim)
    db.commit()
    db.refresh(claim)
    return claim

def get_claim_by_claim_id(db: Session, claim_id: str) -> Optional[Claim]:
    return db.query(Claim).filter(Claim.claim_id == claim_id).first()

def get_claims_by_farmer_id(db: Session, farmer_id: str) -> List[Claim]:
    return db.query(Claim).filter(Claim.farmer_id == farmer_id).order_by(Claim.created_at.desc()).all()

def update_claim_status(db: Session, claim_id: str, new_status: str) -> Claim:
    claim = get_claim_by_claim_id(db, claim_id)
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim ID {claim_id} not found."
        )
    claim.status = new_status
    db.commit()
    db.refresh(claim)
    return claim

def list_claims(
    db: Session,
    status_filter: Optional[str] = None,
    crop_filter: Optional[str] = None,
    district_filter: Optional[str] = None,
    search_query: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
) -> List[Claim]:
    query = db.query(Claim).join(Farmer, Claim.farmer_id == Farmer.farmer_id)

    if status_filter:
        query = query.filter(Claim.status == status_filter.upper())
    if crop_filter:
        query = query.filter(Claim.crop == crop_filter.title())
    if district_filter:
        query = query.filter(Farmer.district.ilike(f"%{district_filter}%"))
    if search_query:
        search_pattern = f"%{search_query}%"
        query = query.filter(
            or_(
                Claim.claim_id.ilike(search_pattern),
                Claim.farmer_id.ilike(search_pattern),
                Farmer.name.ilike(search_pattern),
                Farmer.phone.ilike(search_pattern),
                Claim.survey_number.ilike(search_pattern)
            )
        )

    return query.order_by(Claim.created_at.desc()).offset(skip).limit(limit).all()

def get_claim_stats(db: Session) -> Dict[str, int]:
    claims = db.query(Claim.status).all()
    stats = {
        "total": len(claims),
        "REGISTERED": 0,
        "UNDER_REVIEW": 0,
        "SATELLITE_ANALYSIS": 0,
        "DRONE_VERIFICATION": 0,
        "OFFICER_REVIEW": 0,
        "APPROVED": 0,
        "REJECTED": 0
    }
    for row in claims:
        st = row[0]
        if st in stats:
            stats[st] += 1
    return stats
