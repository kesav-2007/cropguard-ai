import pytest
import numpy as np
from app.config import settings
from app.services.raster_service import compute_ndvi_array, calculate_ndvi_statistics, process_sentinel2_ndvi, process_sentinel1_flood
from app.services.ai.gemini_provider import GeminiProvider

def register_claim_with_boundary(client):
    f_res = client.post("/api/farmers", json={
        "name": "Analysis Test Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "150/A",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.5,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    })
    claim_id = c_res.json()["claimId"]

    # Save field boundary
    client.post(f"/api/claims/{claim_id}/field-boundary", json={
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [81.2580, 16.8040],
                    [81.2590, 16.8040],
                    [81.2590, 16.8050],
                    [81.2580, 16.8050],
                    [81.2580, 16.8040]
                ]
            ]
        }
    })
    return claim_id

def test_ndvi_formula_and_zero_denominator():
    nir = np.array([0.4, 0.0, 0.3])
    red = np.array([0.1, 0.0, 0.1])
    # Expected for idx 0: (0.4 - 0.1) / (0.4 + 0.1) = 0.3 / 0.5 = 0.6
    # Expected for idx 1: zero denominator -> 0.0 (masked invalid)
    # Expected for idx 2: (0.3 - 0.1) / (0.3 + 0.1) = 0.2 / 0.4 = 0.5

    ndvi, valid = compute_ndvi_array(nir, red)
    assert valid[0] is True or valid[0] == True
    assert valid[1] is False or valid[1] == False
    assert abs(ndvi[0] - 0.6) < 1e-4
    assert abs(ndvi[2] - 0.5) < 1e-4

def test_sentinel2_ndvi_processing():
    geom = {
        "type": "Polygon",
        "coordinates": [
            [
                [81.2580, 16.8040],
                [81.2590, 16.8040],
                [81.2590, 16.8050],
                [81.2580, 16.8050],
                [81.2580, 16.8040]
            ]
        ]
    }
    result = process_sentinel2_ndvi("2026-07-28", "2026-08-12", geom)
    assert result.status == "SUCCESS"
    assert result.before is not None
    assert result.after is not None
    assert result.before.meanNdvi > result.after.meanNdvi
    assert result.ndviChange < 0
    assert result.ndviChangePercent < 0

def test_sentinel1_flood_processing():
    geom = {
        "type": "Polygon",
        "coordinates": [
            [
                [81.2580, 16.8040],
                [81.2590, 16.8040],
                [81.2590, 16.8050],
                [81.2580, 16.8050],
                [81.2580, 16.8040]
            ]
        ]
    }
    result = process_sentinel1_flood("2026-07-28", "2026-08-12", geom, field_area_acres=4.5)
    assert result.status == "SUCCESS"
    assert result.waterAffectedAreaPercent > 0
    assert result.waterAffectedAreaAcres > 0

def test_gemini_provider_fallback_parsing():
    provider = GeminiProvider()
    evidence = {
        "claimId": "CLM-TEST-001",
        "crop": "Paddy",
        "damageType": "Flood",
        "fieldAreaAcres": 4.5,
        "sentinel2": {
            "meanNdviBefore": 0.72,
            "meanNdviAfter": 0.31,
            "ndviChangePercent": -56.94
        },
        "sentinel1": {
            "waterAffectedAreaPercent": 59.9
        }
    }
    res = provider.evaluate_claim_evidence(evidence)
    assert res.severity in ["LOW", "MODERATE", "HIGH", "INCONCLUSIVE"]
    assert res.consistencyWithClaim in ["LOW", "MODERATE", "HIGH"]
    assert res.recommendedAction in ["NO_ACTION", "OFFICER_REVIEW", "FIELD_VERIFICATION", "DRONE_VERIFICATION"]
    assert len(res.evidenceSummary) > 0

def test_analysis_api_endpoints(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    claim_id = register_claim_with_boundary(client)

    # 1. Run NDVI Analysis API
    ndvi_res = client.post(f"/api/claims/{claim_id}/analysis/ndvi")
    assert ndvi_res.status_code == 200
    ndvi_data = ndvi_res.json()
    assert ndvi_data["status"] == "SUCCESS"

    # 2. Run Flood Analysis API
    flood_res = client.post(f"/api/claims/{claim_id}/analysis/flood")
    assert flood_res.status_code == 200
    flood_data = flood_res.json()
    assert flood_data["status"] == "SUCCESS"

    # 3. Get Combined Evidence API
    evidence_res = client.get(f"/api/claims/{claim_id}/analysis/evidence")
    assert evidence_res.status_code == 200
    evidence_data = evidence_res.json()
    assert evidence_data["sentinel2"] is not None
    assert evidence_data["sentinel1"] is not None

    # 4. Generate AI Assessment API
    ai_res = client.post(f"/api/claims/{claim_id}/analysis/ai")
    assert ai_res.status_code == 200
    ai_data = ai_res.json()
    assert ai_data["severity"] in ["LOW", "MODERATE", "HIGH", "INCONCLUSIVE"]
    assert "AI-Assisted Assessment" in ai_data["disclaimer"]

    # 5. Get Full Claim Report API
    report_res = client.get(f"/api/claims/{claim_id}/analysis/report")
    assert report_res.status_code == 200
    report_data = report_res.json()
    assert report_data["claim"]["claimId"] == claim_id
    assert report_data["evidence"] is not None
    assert report_data["aiAssessment"] is not None
