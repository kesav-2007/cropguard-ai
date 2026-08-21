import pytest
import numpy as np
from app.config import settings
from app.services.raster_service import compute_ndvi_array, process_sentinel2_ndvi, process_sentinel1_flood
from app.services.satellite.sentinel_service import SentinelSatelliteService
from app.services.satellite.models import SatelliteSceneMetadata
from app.services.ai.gemini_provider import GeminiProvider

def register_claim_with_boundary(client):
    f_res = client.post("/api/farmers", json={
        "name": "Phase 3.5 Hardening Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "200/C",
        "crop": "Paddy",
        "cultivatedAreaAcres": 5.0,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    })
    claim_id = c_res.json().get("claim_id") or c_res.json().get("claimId")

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

def test_live_satellite_mode_no_fake_fallback(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "live")
    # Mock search_imagery on SentinelSatelliteService instead of global httpx.Client.get
    monkeypatch.setattr(SentinelSatelliteService, "search_imagery", lambda self, q: [])

    claim_id = register_claim_with_boundary(client)

    payload = {
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    }

    res = client.post(f"/api/claims/{claim_id}/satellite/search", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "SATELLITE_DATA_UNAVAILABLE"
    assert "LIVE SATELLITE DATA UNAVAILABLE" in data["message"]
    assert data["isDemo"] is False

def test_demo_satellite_mode_tagging(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    claim_id = register_claim_with_boundary(client)

    payload = {
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    }

    res = client.post(f"/api/claims/{claim_id}/satellite/search", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "SUCCESS"
    assert data["isDemo"] is True
    assert data["before"]["isDemo"] is True

def test_reflectance_scaling_factor():
    nir_raw = np.array([4000, 3500])
    red_raw = np.array([1000, 500])

    ndvi, valid = compute_ndvi_array(nir_raw, red_raw)
    assert abs(ndvi[0] - 0.6) < 1e-3

def test_configurable_sar_thresholds_provenance(monkeypatch):
    monkeypatch.setattr(settings, "S1_CHANGE_THRESHOLD_DB", -4.0)
    monkeypatch.setattr(settings, "S1_ABSOLUTE_THRESHOLD_DB", -16.0)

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
    res = process_sentinel1_flood("2026-07-28", "2026-08-12", geom, 5.0)
    assert res.thresholds["changeThresholdDb"] == -4.0
    assert res.thresholds["absoluteThresholdDb"] == -16.0
    assert res.provenance["methodology"] == "Prototype satellite water-change indicator"

def test_gemini_provider_model_and_confidence_label(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_MODEL", "gemini-1.5-pro")
    provider = GeminiProvider()
    assert provider.model_name == "gemini-1.5-pro"

    evidence = {
        "claimId": "CLM-TEST-HARDENING",
        "crop": "Paddy",
        "damageType": "Flood",
        "fieldAreaAcres": 5.0,
        "sentinel2": {"ndviChangePercent": -45.0},
        "sentinel1": {"waterAffectedAreaPercent": 52.0}
    }
    ai_res = provider.evaluate_claim_evidence(evidence)
    assert ai_res.confidenceLabel == "AI interpretation confidence"
    assert any(m in ai_res.model for m in ["gemini-1.5-pro", "gemini-3.5-flash", "gemini-3.1-flash-lite", "gemini-"])
    assert ai_res.aiInputEvidence is not None

def test_status_transition_pipeline(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    claim_id = register_claim_with_boundary(client)

    search_res = client.post(f"/api/claims/{claim_id}/satellite/search", json={
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    })
    assert search_res.status_code == 200

    res_c1 = client.get(f"/api/claims/{claim_id}")
    assert res_c1.status_code == 200
    c1 = res_c1.json()
    assert c1["status"] == "SATELLITE_ANALYSIS"

    ai_res = client.post(f"/api/claims/{claim_id}/analysis/ai")
    assert ai_res.status_code == 200

    res_c2 = client.get(f"/api/claims/{claim_id}")
    assert res_c2.status_code == 200
    c2 = res_c2.json()
    assert c2["status"] == "AI_ASSESSMENT"
