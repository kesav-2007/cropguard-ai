import json
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.config import settings
from app.models.claim import Claim
from app.models.farmer import Farmer
from app.models.field_boundary import FieldBoundary
from app.models.satellite_image import SatelliteImage
from app.models.satellite_analysis import SatelliteAnalysis
from app.models.ai_assessment import AIAssessment
from app.schemas.analysis import (
    NDVIAnalysisResult,
    FloodAnalysisResult,
    CombinedEvidencePayload,
    AIAssessmentResponse,
    ClaimReportResponse
)
from app.services.raster_service import process_sentinel2_ndvi, process_sentinel1_flood
from app.services.area_service import calculate_area_consistency
from app.services.ai.gemini_provider import GeminiProvider

gemini_provider = GeminiProvider()

def run_claim_ndvi_analysis(db: Session, claim_id: str) -> NDVIAnalysisResult:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim ID '{claim_id}' not found.")

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary or not boundary.geometry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No field boundary recorded for Claim ID '{claim_id}'. Field boundary polygon is required for NDVI analysis."
        )

    before_img = db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id, SatelliteImage.image_type == "BEFORE").first()
    after_img = db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id, SatelliteImage.image_type == "AFTER").first()

    before_date = before_img.acquisition_date if before_img else "2026-07-28"
    after_date = after_img.acquisition_date if after_img else "2026-08-12"

    res = process_sentinel2_ndvi(
        before_date=before_date,
        after_date=after_date,
        geojson_polygon=boundary.geometry,
        product_id_before=before_img.product_id if before_img else None,
        product_id_after=after_img.product_id if after_img else None
    )
    res.claimId = claim_id

    if res.status == "SUCCESS" and res.before and res.after:
        analysis_db = db.query(SatelliteAnalysis).filter(
            SatelliteAnalysis.claim_id == claim_id,
            SatelliteAnalysis.analysis_type == "NDVI"
        ).first()

        is_demo_flag = settings.SATELLITE_MODE == "demo"
        if not analysis_db:
            analysis_db = SatelliteAnalysis(
                claim_id=claim_id,
                analysis_type="NDVI",
                satellite="SENTINEL_2",
                before_date=before_date,
                after_date=after_date,
                field_area_acres=boundary.area_acres,
                mean_before=res.before.meanNdvi,
                mean_after=res.after.meanNdvi,
                change_value=res.ndviChange,
                change_percent=res.ndviChangePercent,
                metadata_json=res.model_dump(),
                data_source="DEMO_COPERNICUS_CDSE" if is_demo_flag else "COPERNICUS_CDSE",
                is_demo=is_demo_flag,
                provenance_json=res.provenance
            )
            db.add(analysis_db)
        else:
            analysis_db.before_date = before_date
            analysis_db.after_date = after_date
            analysis_db.field_area_acres = boundary.area_acres
            analysis_db.mean_before = res.before.meanNdvi
            analysis_db.mean_after = res.after.meanNdvi
            analysis_db.change_value = res.ndviChange
            analysis_db.change_percent = res.ndviChangePercent
            analysis_db.metadata_json = res.model_dump()
            analysis_db.is_demo = is_demo_flag
            analysis_db.provenance_json = res.provenance

        db.commit()

    return res

def run_claim_flood_analysis(db: Session, claim_id: str) -> FloodAnalysisResult:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim ID '{claim_id}' not found.")

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if not boundary or not boundary.geometry:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No field boundary recorded for Claim ID '{claim_id}'. Field boundary polygon is required for flood analysis."
        )

    before_img = db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id, SatelliteImage.image_type == "BEFORE").first()
    after_img = db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id, SatelliteImage.image_type == "AFTER").first()

    before_date = before_img.acquisition_date if before_img else "2026-07-28"
    after_date = after_img.acquisition_date if after_img else "2026-08-12"

    res = process_sentinel1_flood(
        before_date=before_date,
        after_date=after_date,
        geojson_polygon=boundary.geometry,
        field_area_acres=boundary.area_acres,
        product_id_before=before_img.product_id if before_img else None,
        product_id_after=after_img.product_id if after_img else None
    )
    res.claimId = claim_id

    if res.status == "SUCCESS":
        analysis_db = db.query(SatelliteAnalysis).filter(
            SatelliteAnalysis.claim_id == claim_id,
            SatelliteAnalysis.analysis_type == "FLOOD"
        ).first()

        is_demo_flag = settings.SATELLITE_MODE == "demo"
        if not analysis_db:
            analysis_db = SatelliteAnalysis(
                claim_id=claim_id,
                analysis_type="FLOOD",
                satellite="SENTINEL_1",
                before_date=before_date,
                after_date=after_date,
                field_area_acres=boundary.area_acres,
                mean_before=0.0,
                mean_after=0.0,
                change_value=res.waterAffectedAreaAcres,
                change_percent=res.waterAffectedAreaPercent,
                metadata_json=res.model_dump(),
                data_source="DEMO_COPERNICUS_CDSE" if is_demo_flag else "COPERNICUS_CDSE",
                is_demo=is_demo_flag,
                thresholds_json=res.thresholds,
                provenance_json=res.provenance
            )
            db.add(analysis_db)
        else:
            analysis_db.before_date = before_date
            analysis_db.after_date = after_date
            analysis_db.field_area_acres = boundary.area_acres
            analysis_db.change_value = res.waterAffectedAreaAcres
            analysis_db.change_percent = res.waterAffectedAreaPercent
            analysis_db.metadata_json = res.model_dump()
            analysis_db.is_demo = is_demo_flag
            analysis_db.thresholds_json = res.thresholds
            analysis_db.provenance_json = res.provenance

        db.commit()

    return res

def get_combined_claim_evidence(db: Session, claim_id: str) -> CombinedEvidencePayload:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim ID '{claim_id}' not found.")

    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    area = boundary.area_acres if boundary else claim.cultivated_area_acres

    ndvi_analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "NDVI").first()
    if not ndvi_analysis and boundary:
        run_claim_ndvi_analysis(db, claim_id)
        ndvi_analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "NDVI").first()

    flood_analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "FLOOD").first()
    if not flood_analysis and boundary:
        run_claim_flood_analysis(db, claim_id)
        flood_analysis = db.query(SatelliteAnalysis).filter(SatelliteAnalysis.claim_id == claim_id, SatelliteAnalysis.analysis_type == "FLOOD").first()

    s2_data = None
    if ndvi_analysis:
        s2_data = {
            "beforeDate": ndvi_analysis.before_date,
            "afterDate": ndvi_analysis.after_date,
            "meanNdviBefore": ndvi_analysis.mean_before,
            "meanNdviAfter": ndvi_analysis.mean_after,
            "ndviChange": ndvi_analysis.change_value,
            "ndviChangePercent": ndvi_analysis.change_percent,
            "provenance": ndvi_analysis.provenance_json
        }

    s1_data = None
    if flood_analysis:
        s1_data = {
            "beforeDate": flood_analysis.before_date,
            "afterDate": flood_analysis.after_date,
            "waterAffectedAreaAcres": flood_analysis.change_value,
            "waterAffectedAreaPercent": flood_analysis.change_percent,
            "thresholds": flood_analysis.thresholds_json,
            "provenance": flood_analysis.provenance_json
        }

    area_consistency = None
    if boundary and boundary.area_acres is not None and boundary.geometry:
        try:
            area_consistency = calculate_area_consistency(db, claim_id)
        except HTTPException:
            area_consistency = None

    from app.services.drone_service import get_drone_evidence_summary
    drone_summary = get_drone_evidence_summary(db, claim_id)

    is_demo_flag = bool(settings.SATELLITE_MODE == "demo" or (ndvi_analysis and ndvi_analysis.is_demo))

    return CombinedEvidencePayload(
        claimId=claim_id,
        crop=claim.crop,
        damageType=claim.damage_type,
        fieldAreaAcres=area,
        sentinel2=s2_data,
        sentinel1=s1_data,
        areaConsistency=area_consistency,
        drone=drone_summary,
        isDemo=is_demo_flag,
        status="VALID"
    )

def generate_ai_claim_assessment(db: Session, claim_id: str) -> AIAssessmentResponse:
    evidence = get_combined_claim_evidence(db, claim_id)
    evidence_dict = evidence.model_dump()

    ai_result = gemini_provider.evaluate_claim_evidence(evidence_dict)
    ai_result.claimId = claim_id

    # Automatically advance claim status pipeline to AI_ASSESSMENT
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if claim and claim.status == "SATELLITE_ANALYSIS":
        claim.status = "AI_ASSESSMENT"

    assessment_db = db.query(AIAssessment).filter(AIAssessment.claim_id == claim_id).first()
    if not assessment_db:
        assessment_db = AIAssessment(
            claim_id=claim_id,
            severity=ai_result.severity,
            evidence_summary=ai_result.evidenceSummary,
            consistency=ai_result.consistencyWithClaim,
            recommended_action=ai_result.recommendedAction,
            limitations=ai_result.limitations,
            confidence=ai_result.confidence,
            model=ai_result.model,
            is_demo=ai_result.isDemo
        )
        db.add(assessment_db)
    else:
        assessment_db.severity = ai_result.severity
        assessment_db.evidence_summary = ai_result.evidenceSummary
        assessment_db.consistency = ai_result.consistencyWithClaim
        assessment_db.recommended_action = ai_result.recommendedAction
        assessment_db.limitations = ai_result.limitations
        assessment_db.confidence = ai_result.confidence
        assessment_db.model = ai_result.model
        assessment_db.is_demo = ai_result.isDemo

    db.commit()
    db.refresh(assessment_db)
    ai_result.id = assessment_db.id
    return ai_result

def get_full_claim_report(db: Session, claim_id: str) -> ClaimReportResponse:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim ID '{claim_id}' not found.")

    farmer = db.query(Farmer).filter(Farmer.farmer_id == claim.farmer_id).first()
    boundary = db.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    sat_images = db.query(SatelliteImage).filter(SatelliteImage.claim_id == claim_id).all()
    
    evidence = get_combined_claim_evidence(db, claim_id)
    
    ai_db = db.query(AIAssessment).filter(AIAssessment.claim_id == claim_id).first()
    ai_resp = None
    if ai_db:
        ai_resp = AIAssessmentResponse(
            id=ai_db.id,
            claimId=claim_id,
            severity=ai_db.severity,
            evidenceSummary=ai_db.evidence_summary or [],
            consistencyWithClaim=ai_db.consistency,
            recommendedAction=ai_db.recommended_action,
            limitations=ai_db.limitations or [],
            confidence=ai_db.confidence,
            confidenceLabel="AI interpretation confidence",
            model=ai_db.model or settings.GEMINI_MODEL,
            isDemo=ai_db.is_demo,
            aiInputEvidence=evidence.model_dump()
        )

    sat_img_dicts = [
        {
            "satellite": img.satellite,
            "acquisitionDate": img.acquisition_date,
            "cloudPercentage": img.cloud_percentage,
            "imageType": img.image_type,
            "imageReference": img.image_reference,
            "dataSource": img.data_source,
            "productId": img.product_id,
            "isDemo": img.is_demo
        } for img in sat_images
    ]

    return ClaimReportResponse(
        claim={
            "claimId": claim.claim_id,
            "farmerId": claim.farmer_id,
            "surveyNumber": claim.survey_number,
            "crop": claim.crop,
            "cultivatedAreaAcres": claim.cultivated_area_acres,
            "damageType": claim.damage_type,
            "damageDate": claim.damage_date,
            "status": claim.status,
            "latitude": claim.latitude,
            "longitude": claim.longitude,
            "createdAt": claim.created_at.isoformat()
        },
        farmer={
            "farmerId": farmer.farmer_id,
            "name": farmer.name,
            "phone": farmer.phone,
            "district": farmer.district,
            "mandal": farmer.mandal,
            "village": farmer.village
        } if farmer else None,
        fieldBoundary={
            "areaAcres": boundary.area_acres,
            "geometry": boundary.geometry
        } if boundary else None,
        satelliteImages=sat_img_dicts,
        evidence=evidence,
        areaConsistency=evidence.areaConsistency,
        droneEvidence=evidence.drone,
        aiAssessment=ai_resp,
        satelliteMode=settings.SATELLITE_MODE
    )
