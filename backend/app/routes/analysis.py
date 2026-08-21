from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.analysis import (
    NDVIAnalysisResult,
    FloodAnalysisResult,
    CombinedEvidencePayload,
    AreaConsistencyResult,
    AIAssessmentResponse,
    ClaimReportResponse
)
from app.services.analysis_service import (
    run_claim_ndvi_analysis,
    run_claim_flood_analysis,
    get_combined_claim_evidence,
    generate_ai_claim_assessment,
    get_full_claim_report
)
from app.services.area_service import calculate_area_consistency

router = APIRouter(prefix="/claims/{claim_id}/analysis", tags=["Satellite & AI Analysis"])

@router.get("/area-consistency", response_model=AreaConsistencyResult, status_code=status.HTTP_200_OK)
def get_area_consistency_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return calculate_area_consistency(db, claim_id)

@router.post("/ndvi", response_model=NDVIAnalysisResult, status_code=status.HTTP_200_OK)
def run_ndvi_analysis_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return run_claim_ndvi_analysis(db, claim_id)

@router.post("/flood", response_model=FloodAnalysisResult, status_code=status.HTTP_200_OK)
def run_flood_analysis_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return run_claim_flood_analysis(db, claim_id)

@router.get("/evidence", response_model=CombinedEvidencePayload)
def get_evidence_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return get_combined_claim_evidence(db, claim_id)

@router.post("/ai", response_model=AIAssessmentResponse, status_code=status.HTTP_200_OK)
def generate_ai_assessment_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return generate_ai_claim_assessment(db, claim_id)

@router.get("/report", response_model=ClaimReportResponse)
def get_claim_report_endpoint(claim_id: str, db: Session = Depends(get_db)):
    return get_full_claim_report(db, claim_id)
