from typing import List, Optional
from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.satellite import SatelliteSearchRequest, SatelliteSearchResponse, SatelliteImageItem
from app.services.satellite_db_service import search_and_store_satellite_images, get_claim_satellite_images, get_claim_satellite_image_by_type

router = APIRouter(prefix="/claims/{claim_id}/satellite", tags=["Satellite Imagery"])

@router.post("/search", response_model=SatelliteSearchResponse, status_code=status.HTTP_200_OK)
def search_satellite_imagery_endpoint(
    claim_id: str,
    search_req: SatelliteSearchRequest,
    db: Session = Depends(get_db)
):
    return search_and_store_satellite_images(db, claim_id, search_req)

@router.get("/images", response_model=List[SatelliteImageItem])
def get_all_satellite_images_endpoint(claim_id: str, db: Session = Depends(get_db)):
    images = get_claim_satellite_images(db, claim_id)
    items = []
    for img in images:
        items.append(
            SatelliteImageItem(
                id=img.id,
                satellite=img.satellite,
                acquisitionDate=img.acquisition_date,
                cloudPercentage=img.cloud_percentage,
                imageReference=img.image_reference,
                thumbnailUrl=img.thumbnail_url,
                imageType=img.image_type,
                bbox=img.bbox,
                metadata=img.metadata_json
            )
        )
    return items

@router.get("/before", response_model=Optional[SatelliteImageItem])
def get_before_satellite_image_endpoint(claim_id: str, db: Session = Depends(get_db)):
    img = get_claim_satellite_image_by_type(db, claim_id, "BEFORE")
    if not img:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No BEFORE satellite imagery record found for Claim ID '{claim_id}'."
        )
    return SatelliteImageItem(
        id=img.id,
        satellite=img.satellite,
        acquisitionDate=img.acquisition_date,
        cloudPercentage=img.cloud_percentage,
        imageReference=img.image_reference,
        thumbnailUrl=img.thumbnail_url,
        imageType=img.image_type,
        bbox=img.bbox,
        metadata=img.metadata_json
    )

@router.get("/after", response_model=Optional[SatelliteImageItem])
def get_after_satellite_image_endpoint(claim_id: str, db: Session = Depends(get_db)):
    img = get_claim_satellite_image_by_type(db, claim_id, "AFTER")
    if not img:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No AFTER satellite imagery record found for Claim ID '{claim_id}'."
        )
    return SatelliteImageItem(
        id=img.id,
        satellite=img.satellite,
        acquisitionDate=img.acquisition_date,
        cloudPercentage=img.cloud_percentage,
        imageReference=img.image_reference,
        thumbnailUrl=img.thumbnail_url,
        imageType=img.image_type,
        bbox=img.bbox,
        metadata=img.metadata_json
    )
