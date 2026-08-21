from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from app.schemas.drone import DroneEvidenceSummary

class NDVIStatistics(BaseModel):
    date: str
    satellite: str = "SENTINEL_2"
    meanNdvi: float
    medianNdvi: float
    minNdvi: float
    maxNdvi: float
    validPixelCount: int
    dataSource: str = "COPERNICUS_CDSE"
    productId: Optional[str] = None

class NDVIAnalysisResult(BaseModel):
    claimId: str
    status: str = "SUCCESS"  # SUCCESS or INSUFFICIENT_DATA
    isDemo: bool = False
    before: Optional[NDVIStatistics] = None
    after: Optional[NDVIStatistics] = None
    ndviChange: float = 0.0
    ndviChangePercent: float = 0.0
    provenance: Dict[str, Any] = Field(default_factory=dict)
    message: str = ""

class FloodAnalysisResult(BaseModel):
    claimId: str
    satellite: str = "SENTINEL_1"
    status: str = "SUCCESS"  # SUCCESS or INSUFFICIENT_DATA
    isDemo: bool = False
    beforeDate: str
    afterDate: str
    fieldAreaAcres: float
    waterAffectedAreaAcres: float
    waterAffectedAreaPercent: float
    thresholds: Dict[str, Any] = Field(default_factory=dict)
    provenance: Dict[str, Any] = Field(default_factory=dict)
    message: str = ""

class AreaConsistencyResult(BaseModel):
    claimId: str
    declaredAreaAcres: float
    boundaryAreaAcres: float
    differenceAcres: float
    differencePercentage: float
    status: str  # CONSISTENT, MINOR_MISMATCH, MISMATCH

class CombinedEvidencePayload(BaseModel):
    claimId: str
    crop: str
    damageType: str
    fieldAreaAcres: float
    sentinel2: Optional[Dict[str, Any]] = None
    sentinel1: Optional[Dict[str, Any]] = None
    areaConsistency: Optional[AreaConsistencyResult] = None
    drone: Optional[DroneEvidenceSummary] = None
    isDemo: bool = False
    status: str = "VALID"

class AIAssessmentResponse(BaseModel):
    id: Optional[int] = None
    claimId: str
    severity: str  # LOW, MODERATE, HIGH, INCONCLUSIVE
    evidenceSummary: List[str]
    consistencyWithClaim: str  # LOW, MODERATE, HIGH
    recommendedAction: str  # NO_ACTION, OFFICER_REVIEW, FIELD_VERIFICATION, DRONE_VERIFICATION
    limitations: List[str]
    confidence: float  # AI interpretation confidence
    confidenceLabel: str = "AI interpretation confidence"
    model: str = "gemini-3.5-flash"
    isDemo: bool = False
    aiInputEvidence: Optional[Dict[str, Any]] = None
    disclaimer: str = "AI-Assisted Assessment — Human Review Required"

    class Config:
        from_attributes = True

class ClaimReportResponse(BaseModel):
    claim: Dict[str, Any]
    farmer: Optional[Dict[str, Any]] = None
    fieldBoundary: Optional[Dict[str, Any]] = None
    satelliteImages: List[Dict[str, Any]] = []
    evidence: CombinedEvidencePayload
    areaConsistency: Optional[AreaConsistencyResult] = None
    droneEvidence: Optional[DroneEvidenceSummary] = None
    aiAssessment: Optional[AIAssessmentResponse] = None
    satelliteMode: str = "live"
