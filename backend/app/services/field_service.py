import math
import json
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.claim import Claim
from app.models.field_boundary import FieldBoundary

EARTH_RADIUS_METERS = 6371000.0
SQ_METERS_PER_ACRE = 4046.8564224

def calculate_polygon_area_acres(coordinates: list) -> float:
    """
    Calculates the approximate area in acres for a GeoJSON Polygon outer ring using spherical projection.
    Coordinates format: [[lng, lat], [lng, lat], ...]
    """
    if not coordinates or len(coordinates) == 0:
        return 0.0

    outer_ring = coordinates[0]
    if not outer_ring or len(outer_ring) < 4:
        return 0.0
    
    # Calculate average latitude for local planar projection scaling
    avg_lat_rad = math.radians(sum(pt[1] for pt in outer_ring[:-1]) / len(outer_ring[:-1]))
    cos_lat = math.cos(avg_lat_rad)

    points_xy = []
    for pt in outer_ring:
        lng_rad = math.radians(pt[0])
        lat_rad = math.radians(pt[1])
        x = EARTH_RADIUS_METERS * lng_rad * cos_lat
        y = EARTH_RADIUS_METERS * lat_rad
        points_xy.append((x, y))

    # Shoelace formula for area of polygon in square meters
    area_sq_m = 0.0
    n = len(points_xy) - 1
    for i in range(n):
        x1, y1 = points_xy[i]
        x2, y2 = points_xy[i + 1]
        area_sq_m += (x1 * y2 - x2 * y1)

    area_sq_m = abs(area_sq_m) / 2.0
    area_acres = area_sq_m / SQ_METERS_PER_ACRE
    return round(area_acres, 2)

def save_or_update_field_boundary(db: Session, claim_id: str, geometry: dict) -> FieldBoundary:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim ID '{claim_id}' not found."
        )

    outer_ring = geometry.get("coordinates", [[]])[0]
    area_acres = calculate_polygon_area_acres(geometry.get("coordinates", []))

    if area_acres <= 0.0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Field boundary polygon must have a non-zero area."
        )

    # Compute centroid for claim latitude/longitude
    centroid_lng = sum(pt[0] for pt in outer_ring[:-1]) / max(len(outer_ring[:-1]), 1)
    centroid_lat = sum(pt[1] for pt in outer_ring[:-1]) / max(len(outer_ring[:-1]), 1)

    # Check existing boundary
    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if boundary:
        boundary.geometry = geometry
        boundary.area_acres = area_acres
    else:
        boundary = FieldBoundary(
            claim_id=claim_id,
            geometry=geometry,
            area_acres=area_acres
        )
        db.add(boundary)

    # Update claim fields
    claim.latitude = round(centroid_lat, 5)
    claim.longitude = round(centroid_lng, 5)
    claim.field_geojson = json.dumps(geometry)

    db.commit()
    db.refresh(boundary)
    db.refresh(claim)
    return boundary

def get_field_boundary(db: Session, claim_id: str) -> FieldBoundary:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim ID '{claim_id}' not found."
        )

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No field boundary recorded for Claim ID '{claim_id}'."
        )
    return boundary

def delete_field_boundary(db: Session, claim_id: str) -> bool:
    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No field boundary found to delete for Claim ID '{claim_id}'."
        )
    
    # Also update claim record
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if claim:
        claim.field_geojson = None

    db.delete(boundary)
    db.commit()
    return True
