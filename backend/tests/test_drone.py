import io
import os
import pytest
from PIL import Image
from app.config import settings
from app.services.drone_service import request_drone_verification, save_drone_upload, process_drone_image, get_drone_evidence
from app.services.drone_comparison_service import compare_satellite_and_drone_evidence
from app.services.ai.gemini_provider import GeminiProvider

def register_claim_with_boundary(client):
    f_res = client.post("/api/farmers", json={
        "name": "Phase 4 Drone Test Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "300/D",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.5,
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

def create_dummy_jpg_bytes(width=100, height=100, color=(34, 139, 34)):
    img = Image.new("RGB", (width, height), color=color)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()

def test_drone_verification_request(client):
    claim_id = register_claim_with_boundary(client)

    res = client.post(f"/api/claims/{claim_id}/drone/request", json={
        "priority": "HIGH",
        "reason": "Verify localized paddy submergence"
    })
    assert res.status_code == 201
    data = res.json()
    assert data["status"] == "REQUESTED"
    assert data["priority"] == "HIGH"

    st_res = client.get(f"/api/claims/{claim_id}/drone")
    assert st_res.status_code == 200
    assert st_res.json()["status"] == "REQUESTED"

def test_drone_upload_invalid_file_extension(client):
    claim_id = register_claim_with_boundary(client)

    files = {"file": ("test.exe", b"executable_binary_data", "application/octet-stream")}
    res = client.post(f"/api/claims/{claim_id}/drone/upload", files=files)
    assert res.status_code == 400
    assert "Unsupported file extension" in res.json()["detail"]

def test_drone_upload_max_file_size(client, monkeypatch):
    monkeypatch.setattr(settings, "DRONE_MAX_UPLOAD_MB", 1)
    claim_id = register_claim_with_boundary(client)

    # 2MB byte buffer exceeding 1MB limit
    large_buf = b"0" * (2 * 1024 * 1024)
    files = {"file": ("large_image.jpg", large_buf, "image/jpeg")}
    res = client.post(f"/api/claims/{claim_id}/drone/upload", files=files)
    assert res.status_code == 400
    assert "exceeds maximum limit" in res.json()["detail"]

def test_drone_upload_corrupt_image(client):
    claim_id = register_claim_with_boundary(client)

    files = {"file": ("corrupt.jpg", b"not_a_real_image_file", "image/jpeg")}
    res = client.post(f"/api/claims/{claim_id}/drone/upload", files=files)
    assert res.status_code == 400
    assert "Corrupted image file" in res.json()["detail"]

def test_drone_upload_and_processing_rgb_indicator(client):
    claim_id = register_claim_with_boundary(client)

    jpg_bytes = create_dummy_jpg_bytes()
    files = {"file": ("drone_field_photo.jpg", jpg_bytes, "image/jpeg")}

    up_res = client.post(f"/api/claims/{claim_id}/drone/upload", files=files)
    assert up_res.status_code == 201
    img_data = up_res.json()
    assert img_data["fileType"] == "JPG"
    image_id = img_data["id"]

    # Process RGB vegetation indicator
    proc_res = client.post(f"/api/claims/{claim_id}/drone/process/{image_id}")
    assert proc_res.status_code == 200
    p_data = proc_res.json()
    assert p_data["analysisType"] == "RGB_VEGETATION_INDICATOR"
    assert "RGB vegetation indicator" in p_data["analysisMethod"]
    assert p_data["vegetationPercentage"] >= 0.0

def test_drone_satellite_comparison(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    monkeypatch.setattr(settings, "DRONE_MODE", "demo")
    claim_id = register_claim_with_boundary(client)

    # 1. Search satellite imagery
    client.post(f"/api/claims/{claim_id}/satellite/search", json={
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    })

    # 2. Upload and process drone image
    jpg_bytes = create_dummy_jpg_bytes()
    files = {"file": ("ortho_uav.jpg", jpg_bytes, "image/jpeg")}
    up_res = client.post(f"/api/claims/{claim_id}/drone/upload", files=files)
    image_id = up_res.json()["id"]
    client.post(f"/api/claims/{claim_id}/drone/process/{image_id}")

    # 3. Compare evidence
    comp_res = client.post(f"/api/claims/{claim_id}/drone/compare")
    assert comp_res.status_code == 200
    comp_data = comp_res.json()
    assert comp_data["consistencyRating"] in ["HIGH_CONSISTENCY", "MODERATE_CONSISTENCY", "LOW_CONSISTENCY", "INCONCLUSIVE"]
    assert len(comp_data["comparisonSummary"]) > 0

def test_gemini_combined_satellite_and_drone_prompt(monkeypatch):
    provider = GeminiProvider()
    combined_evidence = {
        "claimId": "CLM-PHASE4-TEST",
        "crop": "Paddy",
        "damageType": "Flood",
        "fieldAreaAcres": 4.5,
        "sentinel2": {"ndviChangePercent": -48.5},
        "sentinel1": {"waterAffectedAreaPercent": 55.0},
        "drone": {"vegetationPercentage": 45.0, "affectedPercentage": 55.0},
        "comparison": {"consistencyRating": "HIGH_CONSISTENCY"}
    }

    ai_res = provider.evaluate_claim_evidence(combined_evidence)
    assert ai_res.severity in ["LOW", "MODERATE", "HIGH", "INCONCLUSIVE"]
    assert ai_res.recommendedAction in ["NO_ACTION", "OFFICER_REVIEW", "FIELD_VERIFICATION", "ADDITIONAL_DRONE_DATA"]
    assert len(ai_res.evidenceSummary) > 0

def test_drone_status_workflow_pipeline(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    monkeypatch.setattr(settings, "DRONE_MODE", "demo")
    claim_id = register_claim_with_boundary(client)

    # 1. Request drone -> DRONE_VERIFICATION_REQUESTED
    client.post(f"/api/claims/{claim_id}/drone/request", json={"priority": "HIGH", "reason": "Paddy damage"})
    c1 = client.get(f"/api/claims/{claim_id}").json()
    assert c1["status"] == "DRONE_VERIFICATION_REQUESTED"

    # 2. Upload drone photo -> DRONE_EVIDENCE_UPLOADED
    jpg_bytes = create_dummy_jpg_bytes()
    up_res = client.post(f"/api/claims/{claim_id}/drone/upload", files={"file": ("uav_photo.jpg", jpg_bytes, "image/jpeg")})
    image_id = up_res.json()["id"]
    c2 = client.get(f"/api/claims/{claim_id}").json()
    assert c2["status"] == "DRONE_EVIDENCE_UPLOADED"

    # 3. Process drone photo -> DRONE_ANALYSIS
    client.post(f"/api/claims/{claim_id}/drone/process/{image_id}")
    c3 = client.get(f"/api/claims/{claim_id}").json()
    assert c3["status"] == "DRONE_ANALYSIS"

    # 4. Compare evidence -> COMBINED_EVIDENCE
    client.post(f"/api/claims/{claim_id}/drone/compare")
    c4 = client.get(f"/api/claims/{claim_id}").json()
    assert c4["status"] == "COMBINED_EVIDENCE"
