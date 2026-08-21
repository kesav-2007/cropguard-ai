from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app.models.farmer import Farmer
from app.schemas.farmer import FarmerCreate

def generate_farmer_id(db: Session) -> str:
    current_year = 2026
    count = db.query(func.count(Farmer.id)).scalar() or 0
    new_num = count + 1
    return f"FAR-{current_year}-{new_num:06d}"

def register_farmer(db: Session, farmer_in: FarmerCreate) -> Farmer:
    # Check duplicate phone
    existing_phone = db.query(Farmer).filter(Farmer.phone == farmer_in.phone).first()
    if existing_phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Farmer with phone number {farmer_in.phone} is already registered with ID {existing_phone.farmer_id}"
        )

    farmer_id = generate_farmer_id(db)
    farmer = Farmer(
        farmer_id=farmer_id,
        name=farmer_in.name.strip(),
        phone=farmer_in.phone,
        district=farmer_in.district.strip(),
        mandal=farmer_in.mandal.strip(),
        village=farmer_in.village.strip()
    )
    db.add(farmer)
    db.commit()
    db.refresh(farmer)
    return farmer

def get_farmer_by_farmer_id(db: Session, farmer_id: str) -> Optional[Farmer]:
    return db.query(Farmer).filter(Farmer.farmer_id == farmer_id).first()

def get_farmer_by_phone(db: Session, phone: str) -> Optional[Farmer]:
    return db.query(Farmer).filter(Farmer.phone == phone).first()

def list_farmers(db: Session, skip: int = 0, limit: int = 100) -> List[Farmer]:
    return db.query(Farmer).offset(skip).limit(limit).all()
