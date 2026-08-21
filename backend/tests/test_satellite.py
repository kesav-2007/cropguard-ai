import pytest
from app.config import settings

def register_test_claim_with_boundary(client):
    f_res = client.post("/api/farmers", json={
        "name": "Satellite Test Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "99/B",
        "crop": "Paddy",
        "cultivatedAreaAcres": 5.0,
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

def test_satellite_search_without_boundary(client):
    # Register claim without boundary
    f_res = client.post("/api/farmers", json={
        "name": "No Boundary Farmer",
        "phone": "9123456789",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")
    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "10/A",
        "crop": "Paddy",
        "cultivatedAreaAcres": 3.0,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    })
    claim_id = c_res.json()["claimId"]

    payload = {
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    }

    res = client.post(f"/api/claims/{claim_id}/satellite/search", json=payload)
    assert res.status_code == 400
    assert "No field boundary" in res.json()["detail"]

def test_satellite_search_and_metadata_retrieval(client, monkeypatch):
    monkeypatch.setattr(settings, "SATELLITE_MODE", "demo")
    claim_id = register_test_claim_with_boundary(client)

    payload = {
        "beforeStartDate": "2026-07-01",
        "beforeEndDate": "2026-08-04",
        "afterStartDate": "2026-08-06",
        "afterEndDate": "2026-08-20",
        "maxCloudPercentage": 30
    }

    search_res = client.post(f"/api/claims/{claim_id}/satellite/search", json=payload)
    assert search_res.status_code == 200
    data = search_res.json()
    assert data["success"] is True
    assert data["before"] is not None
    assert data["after"] is not None
    assert data["before"]["imageType"] == "BEFORE"
    assert data["after"]["imageType"] == "AFTER"

    # Verify claim status was updated to SATELLITE_ANALYSIS
    claim_res = client.get(f"/api/claims/{claim_id}")
    assert claim_res.json()["status"] == "SATELLITE_ANALYSIS"

    # Get before image endpoint
    before_res = client.get(f"/api/claims/{claim_id}/satellite/before")
    assert before_res.status_code == 200
    assert before_res.json()["imageType"] == "BEFORE"

    # Get after image endpoint
    after_res = client.get(f"/api/claims/{claim_id}/satellite/after")
    assert after_res.status_code == 200
    assert after_res.json()["imageType"] == "AFTER"

    # Get all satellite images list
    images_res = client.get(f"/api/claims/{claim_id}/satellite/images")
    assert images_res.status_code == 200
    assert len(images_res.json()) >= 2
