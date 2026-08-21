from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.claim import Claim
from app.models.field_boundary import FieldBoundary
from app.schemas.analysis import AreaConsistencyResult

def calculate_area_consistency(db: Session, claim_id: str) -> AreaConsistencyResult:
    """
    Calculates area consistency between declared cultivated area and polygon boundary area.
    Thresholds:
      <= 5%: CONSISTENT
      > 5% and <= 15%: MINOR_MISMATCH
      > 15%: MISMATCH
    """
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim ID '{claim_id}' not found."
        )

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary or boundary.area_acres is None or not boundary.geometry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No field boundary recorded for Claim ID '{claim_id}'. Field boundary polygon is required for area consistency verification."
        )

    declared_area = round(float(claim.cultivated_area_acres), 2)
    boundary_area = round(float(boundary.area_acres), 2)

    diff_acres = round(abs(declared_area - boundary_area), 2)
    if declared_area > 0:
        diff_pct = round((diff_acres / declared_area) * 100.0, 2)
    else:
        diff_pct = 0.0

    if diff_pct <= 5.0:
        area_status = "CONSISTENT"
    elif diff_pct <= 15.0:
        area_status = "MINOR_MISMATCH"
    else:
        area_status = "MISMATCH"

    return AreaConsistencyResult(
        claimId=claim_id,
        declaredAreaAcres=declared_area,
        boundaryAreaAcres=boundary_area,
        differenceAcres=diff_acres,
        differencePercentage=diff_pct,
        status=area_status
    )
