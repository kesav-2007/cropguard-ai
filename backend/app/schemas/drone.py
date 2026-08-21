from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, field_validator

class DroneVerificationRequest(BaseModel):
    priority: str = Field("MEDIUM", example="HIGH")
    reason: Optional[str] = Field("Verify localized flood inundation and crop damage", example="Officer request")

    @field_validator("priority")
    def validate_priority(cls, v):
        upper_v = v.strip().upper()
        allowed = ["LOW", "MEDIUM", "HIGH", "URGENT"]
        if upper_v not in allowed:
            raise ValueError(f"Priority must be one of: {', '.join(allowed)}")
        return upper_v

class DroneVerificationResponse(BaseModel):
    id: int
    claimId: str
    status: str
    requestedAt: str
    requestedBy: str
    priority: str
    reason: Optional[str] = None
    completedAt: Optional[str] = None

class DroneUploadResponse(BaseModel):
    success: bool = True
    claimId: str
    droneId: str
    filename: str
    message: str = "Drone image uploaded successfully"

class DroneImageResponse(BaseModel):
    id: int
    droneId: Optional[str] = None
    claimId: str
    verificationId: Optional[int] = None
    filename: str
    fileType: str
    fileSize: int
    captureDate: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    altitude: Optional[float] = None
    resolutionCm: Optional[float] = None
    imageWidth: Optional[int] = None
    imageHeight: Optional[int] = None
    isOrthomosaic: bool = False
    isGeoreferenced: bool = False
    fieldOverlapVerified: bool = False
    crs: Optional[str] = None
    filePath: Optional[str] = None
    processingStatus: str = "UPLOADED"
    qualityScore: Optional[float] = None
    qualityLabel: Optional[str] = None
    isDemo: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ImageQualitySummary(BaseModel):
    score: float
    label: str

class VegetationIndicatorSummary(BaseModel):
    method: str = "RGB_EXG"
    meanExG: float

class DroneAnalysisEndpointResult(BaseModel):
    claimId: str
    droneId: str
    status: str = "SUCCESS"
    isDemo: bool = False
    imageQuality: ImageQualitySummary
    vegetationIndicator: VegetationIndicatorSummary
    affectedPercentage: float
    affectedAreaMethod: str = "RGB vegetation segmentation"
    limitations: List[str] = Field(default_factory=lambda: [
        "RGB drone imagery does not provide true NDVI.",
        "Affected-area estimation depends on lighting, image angle and segmentation quality."
    ])

class DroneEvidenceSummary(BaseModel):
    droneId: str
    imageQuality: ImageQualitySummary
    vegetationIndicator: VegetationIndicatorSummary
    affectedPercentage: float
    affectedAreaMethod: str = "RGB vegetation segmentation"
    limitations: List[str] = Field(default_factory=lambda: [
        "RGB drone imagery does not provide true NDVI.",
        "Affected-area estimation depends on lighting, image angle and segmentation quality."
    ])

class DroneAnalysisResult(BaseModel):
    id: Optional[int] = None
    claimId: str
    imageId: int
    droneId: Optional[str] = None
    analysisType: str = "RGB_VEGETATION_INDICATOR"
    fieldAreaAcres: Optional[float] = None
    vegetationAreaAcres: Optional[float] = None
    potentiallyAffectedAreaAcres: Optional[float] = None
    waterIndicatorAreaAcres: Optional[float] = None
    vegetationPercentage: float
    affectedPercentage: float
    waterPercentage: float = 0.0
    analysisMethod: str = "Visible Green Vegetation Index (VGI / ExG)"
    thresholds: Dict[str, Any] = Field(default_factory=dict)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    isDemo: bool = False
    processingStatus: str = "COMPLETED"

class DroneComparisonResult(BaseModel):
    claimId: str
    satelliteMetrics: Dict[str, Any]
    droneMetrics: Dict[str, Any]
    consistencyRating: str
    comparisonSummary: List[str]
    provenance: Dict[str, Any] = Field(default_factory=dict)
