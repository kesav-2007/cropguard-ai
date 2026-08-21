from typing import List, Dict, Any
from pydantic import BaseModel, field_validator

class GeoJSONPolygon(BaseModel):
    type: str = "Polygon"
    coordinates: List[List[List[float]]]

    @field_validator("type")
    def validate_type(cls, v):
        if v != "Polygon":
            raise ValueError("Geometry type must be 'Polygon'")
        return v

    @field_validator("coordinates")
    def validate_coordinates(cls, v):
        if not v or len(v) == 0:
            raise ValueError("Polygon coordinates cannot be empty")
        
        outer_ring = v[0]
        if len(outer_ring) < 4:
            raise ValueError("Polygon outer ring must contain at least 4 coordinate points (3 vertices + 1 closing point)")

        # Verify GeoJSON coordinates format: [longitude, latitude]
        for coord in outer_ring:
            if len(coord) < 2:
                raise ValueError("Each coordinate point must be a pair [longitude, latitude]")
            lng, lat = coord[0], coord[1]
            if not (-180.0 <= lng <= 180.0):
                raise ValueError(f"Longitude {lng} is invalid. Longitude must be between -180 and 180.")
            if not (-90.0 <= lat <= 90.0):
                raise ValueError(f"Latitude {lat} is invalid. Latitude must be between -90 and 90.")

        # Verify polygon is closed (first coordinate equals last coordinate)
        first_pt = outer_ring[0]
        last_pt = outer_ring[-1]
        if abs(first_pt[0] - last_pt[0]) > 1e-6 or abs(first_pt[1] - last_pt[1]) > 1e-6:
            raise ValueError("Polygon outer ring must be closed (first coordinate must equal last coordinate)")

        return v

class FieldBoundaryCreate(BaseModel):
    geometry: GeoJSONPolygon

class FieldBoundaryResponse(BaseModel):
    success: bool
    claimId: str
    areaAcres: float
    geometry: Dict[str, Any]
