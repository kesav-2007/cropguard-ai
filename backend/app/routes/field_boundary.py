from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.field_boundary import FieldBoundaryCreate, FieldBoundaryResponse
from app.services.field_service import save_or_update_field_boundary, get_field_boundary, delete_field_boundary

router = APIRouter(prefix="/claims/{claim_id}/field-boundary", tags=["Field Boundaries"])

@router.post("", response_model=FieldBoundaryResponse, status_code=status.HTTP_200_OK)
def create_or_update_field_boundary_endpoint(
    claim_id: str,
    boundary_in: FieldBoundaryCreate,
    db: Session = Depends(get_db)
):
    boundary = save_or_update_field_boundary(db, claim_id, boundary_in.geometry.model_dump())
    return FieldBoundaryResponse(
        success=True,
        claimId=claim_id,
        areaAcres=boundary.area_acres,
        geometry=boundary.geometry
    )

@router.get("", response_model=FieldBoundaryResponse)
def get_field_boundary_endpoint(claim_id: str, db: Session = Depends(get_db)):
    boundary = get_field_boundary(db, claim_id)
    return FieldBoundaryResponse(
        success=True,
        claimId=claim_id,
        areaAcres=boundary.area_acres,
        geometry=boundary.geometry
    )

@router.delete("")
def delete_field_boundary_endpoint(claim_id: str, db: Session = Depends(get_db)):
    delete_field_boundary(db, claim_id)
    return {
        "success": True,
        "claimId": claim_id,
        "message": "Field boundary deleted successfully."
    }
