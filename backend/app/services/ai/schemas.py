from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class GeminiEvidenceInput(BaseModel):
    crop: str
    damageType: str
    fieldAreaAcres: float
    ndviBefore: Optional[float] = None
    ndviAfter: Optional[float] = None
    ndviChangePercent: Optional[float] = None
    waterAffectedAreaPercent: Optional[float] = None

class GeminiStructuredOutput(BaseModel):
    severity: str  # LOW, MODERATE, HIGH, INCONCLUSIVE
    evidenceSummary: List[str]
    consistencyWithClaim: str  # LOW, MODERATE, HIGH
    recommendedAction: str  # NO_ACTION, OFFICER_REVIEW, FIELD_VERIFICATION, DRONE_VERIFICATION
    limitations: List[str]
    confidence: float
