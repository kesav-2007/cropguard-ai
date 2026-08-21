from typing import Dict, Any, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.claim import Claim
from app.schemas.drone import DroneComparisonResult
from app.services.analysis_service import get_combined_claim_evidence
from app.services.drone_service import get_drone_evidence

def compare_satellite_and_drone_evidence(db: Session, claim_id: str) -> DroneComparisonResult:
    claim = db.query(Claim).filter(Claim.claim_id == claim_id).first()
    if not claim:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Claim ID '{claim_id}' not found.")

    sat_evidence = get_combined_claim_evidence(db, claim_id)
    drone_evidence = get_drone_evidence(db, claim_id)

    sat_dict = sat_evidence.model_dump()
    drone_dict = drone_evidence.model_dump() if drone_evidence else None

    if not drone_dict:
        return DroneComparisonResult(
            claimId=claim_id,
            satelliteMetrics=sat_dict,
            droneMetrics={},
            consistencyRating="INCONCLUSIVE",
            comparisonSummary=[
                "No processed drone evidence available for cross-source comparison.",
                "Upload and process a high-resolution drone image to calculate consistency rating."
            ],
            provenance={
                "methodology": "Cross-Source Evidence Comparison Engine",
                "satelliteResolution": "10m Sentinel-2 / 20m Sentinel-1 SAR",
                "droneResolution": "N/A"
            }
        )

    s2 = sat_dict.get("sentinel2") or {}
    s1 = sat_dict.get("sentinel1") or {}

    sat_ndvi_drop = abs(s2.get("ndviChangePercent", 0.0))
    sat_water_pct = s1.get("waterAffectedAreaPercent", 0.0)

    drone_affected_pct = drone_dict.get("affectedPercentage", 0.0)
    drone_water_pct = drone_dict.get("waterPercentage", 0.0)

    summary_bullets = []

    # Cross-source rule evaluation
    sat_indicates_severe = (sat_ndvi_drop > 30.0) or (sat_water_pct > 30.0)
    drone_indicates_severe = (drone_affected_pct > 35.0) or (drone_water_pct > 30.0)

    if sat_indicates_severe and drone_indicates_severe:
        rating = "HIGH_CONSISTENCY"
        summary_bullets.append("Both satellite data and high-resolution drone imagery independently confirm significant field-level vegetation disturbance.")
        if sat_water_pct > 30.0 and drone_water_pct > 30.0:
            summary_bullets.append(f"Satellite SAR detected {sat_water_pct}% water change, consistent with drone visual water indicator of {drone_water_pct}%.")
    elif not sat_indicates_severe and not drone_indicates_severe:
        rating = "HIGH_CONSISTENCY"
        summary_bullets.append("Both satellite and drone imagery confirm relative field stability with minimal disturbance detected.")
    elif sat_indicates_severe != drone_indicates_severe:
        rating = "MODERATE_CONSISTENCY"
        summary_bullets.append("Satellite and drone observations show partial variance. This may stem from different acquisition dates, cloud masking, or spatial resolution differences (10m vs 5cm).")
        if sat_ndvi_drop > 30.0 and drone_affected_pct < 20.0:
            summary_bullets.append(f"Satellite NDVI dropped by {sat_ndvi_drop}%, but high-resolution drone imagery detected lower localized affected area ({drone_affected_pct}%). Field verification recommended.")
    else:
        rating = "INCONCLUSIVE"
        summary_bullets.append("Insufficient data overlap between satellite and drone acquisition windows to establish definitive consistency.")

    # Advance claim workflow status
    if claim.status in ["DRONE_EVIDENCE_UPLOADED", "DRONE_ANALYSIS"]:
        claim.status = "COMBINED_EVIDENCE"
        db.commit()

    return DroneComparisonResult(
        claimId=claim_id,
        satelliteMetrics={
            "ndviChangePercent": s2.get("ndviChangePercent", 0.0),
            "waterAffectedAreaPercent": s1.get("waterAffectedAreaPercent", 0.0),
            "waterAffectedAreaAcres": s1.get("waterAffectedAreaAcres", 0.0)
        },
        droneMetrics={
            "vegetationPercentage": drone_dict.get("vegetationPercentage", 0.0),
            "affectedPercentage": drone_dict.get("affectedPercentage", 0.0),
            "waterPercentage": drone_dict.get("waterPercentage", 0.0),
            "potentiallyAffectedAreaAcres": drone_dict.get("potentiallyAffectedAreaAcres"),
            "waterIndicatorAreaAcres": drone_dict.get("waterIndicatorAreaAcres")
        },
        consistencyRating=rating,
        comparisonSummary=summary_bullets,
        provenance={
            "methodology": "Cross-Source Evidence Comparison Engine",
            "satelliteResolution": "10m Sentinel-2 / 20m Sentinel-1 SAR",
            "droneResolution": f"{drone_dict.get('provenance', {}).get('resolutionCm', 5)} cm/pixel",
            "comparisonDate": sat_dict.get("claimId")
        }
    )
