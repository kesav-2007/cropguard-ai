from app.schemas.farmer import FarmerCreate, FarmerResponse, FarmerRegistrationResult
from app.schemas.claim import ClaimCreate, ClaimResponse, ClaimCreationResult, ClaimStatusUpdate
from app.schemas.ivr import IVRInputRequest, IVRResponse
from app.schemas.sms import SMSSendRequest, SMSSendResponse, SMSMessageResponse
from app.schemas.field_boundary import GeoJSONPolygon, FieldBoundaryCreate, FieldBoundaryResponse
from app.schemas.satellite import SatelliteSearchRequest, SatelliteImageItem, SatelliteSearchResponse
from app.schemas.analysis import (
    NDVIStatistics,
    NDVIAnalysisResult,
    FloodAnalysisResult,
    CombinedEvidencePayload,
    AIAssessmentResponse,
    ClaimReportResponse
)
from app.schemas.drone import (
    DroneVerificationRequest,
    DroneVerificationResponse,
    DroneImageResponse,
    DroneAnalysisResult,
    DroneComparisonResult
)
from app.schemas.auth import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse
)

__all__ = [
    "FarmerCreate",
    "FarmerResponse",
    "FarmerRegistrationResult",
    "ClaimCreate",
    "ClaimResponse",
    "ClaimCreationResult",
    "ClaimStatusUpdate",
    "IVRInputRequest",
    "IVRResponse",
    "SMSSendRequest",
    "SMSSendResponse",
    "SMSMessageResponse",
    "GeoJSONPolygon",
    "FieldBoundaryCreate",
    "FieldBoundaryResponse",
    "SatelliteSearchRequest",
    "SatelliteImageItem",
    "SatelliteSearchResponse",
    "NDVIStatistics",
    "NDVIAnalysisResult",
    "FloodAnalysisResult",
    "CombinedEvidencePayload",
    "AIAssessmentResponse",
    "ClaimReportResponse",
    "DroneVerificationRequest",
    "DroneVerificationResponse",
    "DroneImageResponse",
    "DroneAnalysisResult",
    "DroneComparisonResult",
    "UserRegisterRequest",
    "UserLoginRequest",
    "UserResponse",
    "TokenResponse",
]
