from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.farmer import FarmerCreate, FarmerResponse, FarmerRegistrationResult
from app.services.farmer_service import register_farmer, get_farmer_by_farmer_id, list_farmers

router = APIRouter(prefix="/farmers", tags=["Farmers"])

@router.post("", response_model=FarmerRegistrationResult, status_code=status.HTTP_201_CREATED)
def create_farmer_endpoint(farmer_in: FarmerCreate, db: Session = Depends(get_db)):
    farmer = register_farmer(db, farmer_in)
    return FarmerRegistrationResult(
        success=True,
        farmerId=farmer.farmer_id,
        message="Farmer registered successfully"
    )

@router.get("/{farmer_id}", response_model=FarmerResponse)
def get_farmer_endpoint(farmer_id: str, db: Session = Depends(get_db)):
    farmer = get_farmer_by_farmer_id(db, farmer_id)
    if not farmer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Farmer with ID '{farmer_id}' not found."
        )
    return farmer

@router.get("", response_model=List[FarmerResponse])
def list_farmers_endpoint(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return list_farmers(db, skip=skip, limit=limit)
