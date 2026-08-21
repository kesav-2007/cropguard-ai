from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class SatelliteSearchRequest(BaseModel):
    beforeStartDate: str = Field(..., example="2026-07-01")
    beforeEndDate: str = Field(..., example="2026-08-04")
    afterStartDate: str = Field(..., example="2026-08-06")
    afterEndDate: str = Field(..., example="2026-08-20")
    maxCloudPercentage: float = Field(30.0, ge=0.0, le=100.0)

    @field_validator("beforeStartDate", "beforeEndDate", "afterStartDate", "afterEndDate")
    def validate_date(cls, v):
        try:
            datetime.strptime(v.strip(), "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"Date '{v}' must be in valid YYYY-MM-DD format.")
        return v.strip()

class SatelliteImageItem(BaseModel):
    id: Optional[int] = None
    satellite: str
    acquisitionDate: str
    cloudPercentage: Optional[float] = None
    imageReference: str
    thumbnailUrl: Optional[str] = None
    imageType: str
    bbox: Optional[List[float]] = None
    metadata: Optional[Dict[str, Any]] = None
    dataSource: str = "COPERNICUS_CDSE"
    productId: Optional[str] = None
    isDemo: bool = False
    processingStatus: str = "AVAILABLE"

    class Config:
        from_attributes = True

class SatelliteSearchResponse(BaseModel):
    success: bool
    claimId: str
    status: str = "SUCCESS"  # SUCCESS or SATELLITE_DATA_UNAVAILABLE
    isDemo: bool = False
    before: Optional[SatelliteImageItem] = None
    after: Optional[SatelliteImageItem] = None
    availableScenesCount: int = 0
    availableScenes: List[SatelliteImageItem] = []
    message: str
