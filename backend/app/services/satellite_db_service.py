from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.models.claim import Claim
from app.models.field_boundary import FieldBoundary
from app.models.satellite_image import SatelliteImage
from app.schemas.satellite import SatelliteSearchRequest, SatelliteImageItem, SatelliteSearchResponse
from app.services.satellite.sentinel_service import SentinelSatelliteService
from app.services.satellite.models import SatelliteSearchQuery

sentinel_service = SentinelSatelliteService()

def search_and_store_satellite_images(
    db: Session,
    claim_id: str,
    req: SatelliteSearchRequest
) -> SatelliteSearchResponse:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim ID '{claim_id}' not found."
        )

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary or not boundary.geometry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No field boundary recorded for Claim ID '{claim_id}'. Please record a field boundary polygon before satellite search."
        )

    geojson_poly = boundary.geometry

    # Query Sentinel-2 for BEFORE period
    query_before_s2 = SatelliteSearchQuery(
        geojson_polygon=geojson_poly,
        start_date=req.beforeStartDate,
        end_date=req.beforeEndDate,
        satellite="SENTINEL_2",
        max_cloud_percentage=req.maxCloudPercentage
    )
    before_s2_scenes = sentinel_service.search_imagery(query_before_s2)

    # Query Sentinel-2 for AFTER period
    query_after_s2 = SatelliteSearchQuery(
        geojson_polygon=geojson_poly,
        start_date=req.afterStartDate,
        end_date=req.afterEndDate,
        satellite="SENTINEL_2",
        max_cloud_percentage=req.maxCloudPercentage
    )
    after_s2_scenes = sentinel_service.search_imagery(query_after_s2)

    # Query Sentinel-1 (Radar SAR) for AFTER period
    query_after_s1 = SatelliteSearchQuery(
        geojson_polygon=geojson_poly,
        start_date=req.afterStartDate,
        end_date=req.afterEndDate,
        satellite="SENTINEL_1"
    )
    after_s1_scenes = sentinel_service.search_imagery(query_after_s1)

    all_found_scenes = before_s2_scenes + after_s2_scenes + after_s1_scenes

    # If in LIVE mode and no live satellite data retrieved
    if not all_found_scenes:
        return SatelliteSearchResponse(
            success=False,
            claimId=claim_id,
            status="SATELLITE_DATA_UNAVAILABLE",
            isDemo=False,
            before=None,
            after=None,
            availableScenesCount=0,
            availableScenes=[],
            message="LIVE SATELLITE DATA UNAVAILABLE: Live satellite data could not be retrieved from Copernicus catalog for the requested period."
        )

    best_before_scene = sorted(
        before_s2_scenes,
        key=lambda x: (x.cloud_percentage if x.cloud_percentage is not None else 100, x.acquisition_date),
    )[0] if before_s2_scenes else None

    best_after_scene = None
    if after_s2_scenes:
        best_after_scene = sorted(
            after_s2_scenes,
            key=lambda x: (x.cloud_percentage if x.cloud_percentage is not None else 100, x.acquisition_date),
        )[0]
    elif after_s1_scenes:
        best_after_scene = after_s1_scenes[0]

    # Clear previous satellite_images records for this claim if replacing
    db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id).delete()

    db_before_item = None
    if best_before_scene:
        is_demo_flag = best_before_scene.metadata_json.get("is_demo", False)
        data_src = best_before_scene.metadata_json.get("data_source", "COPERNICUS_CDSE")
        img_before = SatelliteImage(
            claim_id=claim_id,
            satellite=best_before_scene.satellite,
            acquisition_date=best_before_scene.acquisition_date,
            cloud_percentage=best_before_scene.cloud_percentage,
            image_type="BEFORE",
            image_reference=best_before_scene.image_reference,
            thumbnail_url=best_before_scene.thumbnail_url,
            bbox=best_before_scene.bbox,
            metadata_json=best_before_scene.metadata_json,
            data_source=data_src,
            product_id=best_before_scene.id,
            is_demo=is_demo_flag
        )
        db.add(img_before)
        db.flush()
        db_before_item = SatelliteImageItem(
            id=img_before.id,
            satellite=img_before.satellite,
            acquisitionDate=img_before.acquisition_date,
            cloudPercentage=img_before.cloud_percentage,
            imageReference=img_before.image_reference,
            thumbnailUrl=img_before.thumbnail_url,
            imageType=img_before.image_type,
            bbox=img_before.bbox,
            metadata=img_before.metadata_json,
            dataSource=data_src,
            productId=best_before_scene.id,
            isDemo=is_demo_flag
        )

    db_after_item = None
    if best_after_scene:
        is_demo_flag = best_after_scene.metadata_json.get("is_demo", False)
        data_src = best_after_scene.metadata_json.get("data_source", "COPERNICUS_CDSE")
        img_after = SatelliteImage(
            claim_id=claim_id,
            satellite=best_after_scene.satellite,
            acquisition_date=best_after_scene.acquisition_date,
            cloud_percentage=best_after_scene.cloud_percentage,
            image_type="AFTER",
            image_reference=best_after_scene.image_reference,
            thumbnail_url=best_after_scene.thumbnail_url,
            bbox=best_after_scene.bbox,
            metadata_json=best_after_scene.metadata_json,
            data_source=data_src,
            product_id=best_after_scene.id,
            is_demo=is_demo_flag
        )
        db.add(img_after)
        db.flush()
        db_after_item = SatelliteImageItem(
            id=img_after.id,
            satellite=img_after.satellite,
            acquisitionDate=img_after.acquisition_date,
            cloudPercentage=img_after.cloud_percentage,
            imageReference=img_after.image_reference,
            thumbnailUrl=img_after.thumbnail_url,
            imageType=img_after.image_type,
            bbox=img_after.bbox,
            metadata=img_after.metadata_json,
            dataSource=data_src,
            productId=best_after_scene.id,
            isDemo=is_demo_flag
        )

    claim.status = "SATELLITE_ANALYSIS"
    db.commit()

    is_overall_demo = any(s.metadata_json.get("is_demo", False) for s in all_found_scenes)

    all_items = [
        SatelliteImageItem(
            satellite=s.satellite,
            acquisitionDate=s.acquisition_date,
            cloudPercentage=s.cloud_percentage,
            imageReference=s.image_reference,
            thumbnailUrl=s.thumbnail_url,
            imageType="SCENE",
            bbox=s.bbox,
            metadata=s.metadata_json,
            dataSource=s.metadata_json.get("data_source", "COPERNICUS_CDSE"),
            productId=s.id,
            isDemo=s.metadata_json.get("is_demo", False)
        )
        for s in all_found_scenes
    ]

    return SatelliteSearchResponse(
        success=True,
        claimId=claim_id,
        status="SUCCESS",
        isDemo=is_overall_demo,
        before=db_before_item,
        after=db_after_item,
        availableScenesCount=len(all_found_scenes),
        availableScenes=all_items,
        message=f"Found {len(all_found_scenes)} Sentinel scenes. Best before & after imagery selected."
    )

def get_claim_satellite_images(db: Session, claim_id: str) -> List[SatelliteImage]:
    return db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id).order_by(SatelliteImage.created_at.desc()).all()

def get_claim_satellite_image_by_type(db: Session, claim_id: str, image_type: str) -> Optional[SatelliteImage]:
    return db.query(SatelliteImage).filter(
        SatelliteImage.claim_id == claim_id,
        SatelliteImage.image_type == image_type.upper()
    ).first()
