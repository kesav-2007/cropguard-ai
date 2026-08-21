import io
import uuid
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app
from app.config import settings

client = TestClient(app)

def create_test_farmer_and_claim(client):
    unique = str(uuid.uuid4().int)[:8]
    f_res = client.post("/api/farmers", json={
        "name": f"Drone Farmer {unique}",
        "phone": f"97{unique}"[:10],
        "district": "Krishna",
        "mandal": "Gudivada",
        "village": "Mandavalli"
    })
    farmer_id = f_res.json().get("farmerId") or f_res.json().get("farmer_id")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": f"DRN-{unique}",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.5,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    })
    claim_id = c_res.json().get("claimId") or c_res.json().get("claim_id")
    return claim_id

def create_sample_image_bytes(fmt="JPEG", width=600, height=600, color=(50, 180, 50)):
    buf = io.BytesIO()
    img = Image.new("RGB", (width, height), color=color)
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf.getvalue()

def test_1_valid_jpeg_upload(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("field_drone.jpg", img_bytes, "image/jpeg")}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["claimId"] == claim_id
    assert data["droneId"].startswith("DRN-")
    assert "drone_" in data["filename"]
    assert "uploaded successfully" in data["message"].lower()

def test_2_valid_png_upload(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="PNG")

    res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("field_drone.png", img_bytes, "image/png")}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["droneId"].startswith("DRN-")
    assert data["filename"].endswith(".png")

def test_3_unsupported_file_type(client):
    claim_id = create_test_farmer_and_claim(client)
    res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("document.pdf", b"%PDF-1.4 sample content", "application/pdf")}
    )
    assert res.status_code == 400
    assert "unsupported" in res.json()["detail"].lower()

def test_4_file_too_large(client, monkeypatch):
    monkeypatch.setattr(settings, "DRONE_MAX_UPLOAD_MB", 1)
    claim_id = create_test_farmer_and_claim(client)
    large_bytes = b"0" * (2 * 1024 * 1024)

    res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("large_image.jpg", large_bytes, "image/jpeg")}
    )
    assert res.status_code == 400
    assert "exceeds maximum limit" in res.json()["detail"].lower()

def test_5_missing_claim_upload(client):
    img_bytes = create_sample_image_bytes()
    res = client.post(
        "/api/claims/CLM-9999-999999/drone",
        files={"file": ("image.jpg", img_bytes, "image/jpeg")}
    )
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()

def test_6_invalid_drone_id_analysis(client):
    claim_id = create_test_farmer_and_claim(client)
    res = client.post(f"/api/claims/{claim_id}/drone/DRN-INVALID-999/analysis")
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()

def test_7_image_quality_analysis(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG", width=1200, height=1200)

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("hd_drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]

    an_res = client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")
    assert an_res.status_code == 200
    data = an_res.json()
    assert "imageQuality" in data
    assert "score" in data["imageQuality"]
    assert data["imageQuality"]["label"] in ["GOOD", "ACCEPTABLE", "POOR"]

def test_8_rgb_exg_calculation(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("rgb_drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]

    an_res = client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")
    assert an_res.status_code == 200
    data = an_res.json()
    assert data["vegetationIndicator"]["method"] == "RGB_EXG"
    assert isinstance(data["vegetationIndicator"]["meanExG"], float)
    assert "RGB drone imagery does not provide true NDVI." in data["limitations"]

def test_9_affected_area_calculation(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("affected_drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]

    an_res = client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")
    assert an_res.status_code == 200
    data = an_res.json()
    assert "affectedPercentage" in data
    assert isinstance(data["affectedPercentage"], float)
    assert data["affectedAreaMethod"] == "RGB vegetation segmentation"

def test_10_combined_evidence(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]
    client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")

    ev_res = client.get(f"/api/claims/{claim_id}/analysis/evidence")
    assert ev_res.status_code == 200
    ev = ev_res.json()
    assert "drone" in ev
    assert ev["drone"] is not None
    assert ev["drone"]["droneId"] == drone_id
    assert "imageQuality" in ev["drone"]
    assert "vegetationIndicator" in ev["drone"]

def test_11_gemini_ai_assessment_with_drone_evidence(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]
    client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")

    ai_res = client.post(f"/api/claims/{claim_id}/analysis/ai")
    assert ai_res.status_code == 200
    data = ai_res.json()
    assert "severity" in data
    assert "evidenceSummary" in data
    assert data["disclaimer"] == "AI-Assisted Assessment — Human Review Required"

def test_12_full_claim_report(client):
    claim_id = create_test_farmer_and_claim(client)
    img_bytes = create_sample_image_bytes(fmt="JPEG")

    up_res = client.post(
        f"/api/claims/{claim_id}/drone",
        files={"file": ("drone.jpg", img_bytes, "image/jpeg")}
    )
    drone_id = up_res.json()["droneId"]
    client.post(f"/api/claims/{claim_id}/drone/{drone_id}/analysis")

    rep_res = client.get(f"/api/claims/{claim_id}/analysis/report")
    assert rep_res.status_code == 200
    rep = rep_res.json()
    assert "droneEvidence" in rep
    assert rep["droneEvidence"] is not None
    assert rep["droneEvidence"]["droneId"] == drone_id
    assert "satelliteMode" in rep
