import uuid
import pytest
from app.models.field_boundary import FieldBoundary

def create_farmer_and_claim(client, declared_area: float):
    unique_suffix = str(uuid.uuid4().int)[:8]
    f_res = client.post("/api/farmers", json={
        "name": f"Area Test Farmer {unique_suffix}",
        "phone": f"98{unique_suffix}"[:10],
        "district": "Krishna",
        "mandal": "Gudivada",
        "village": "Mandavalli"
    })
    farmer_id = f_res.json().get("farmerId") or f_res.json().get("farmer_id")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": f"SURV-{unique_suffix}",
        "crop": "Paddy",
        "cultivatedAreaAcres": declared_area,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    })
    claim_id = c_res.json().get("claimId") or c_res.json().get("claim_id")
    return claim_id

def set_field_boundary(client, claim_id: str, boundary_area_acres: float, db_session):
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
    fb = db_session.query(FieldBoundary).filter(FieldBoundary.claim_id == claim_id).first()
    if fb:
        fb.area_acres = boundary_area_acres
        db_session.commit()

def test_area_consistency_mismatch_case_a(client, db_session):
    """Test A: 5.2 declared / 4.1 boundary -> MISMATCH (21.15%)"""
    claim_id = create_farmer_and_claim(client, 5.2)
    set_field_boundary(client, claim_id, boundary_area_acres=4.1, db_session=db_session)

    res = client.get(f"/api/claims/{claim_id}/analysis/area-consistency")
    assert res.status_code == 200
    data = res.json()
    assert data["claimId"] == claim_id
    assert data["declaredAreaAcres"] == 5.2
    assert data["boundaryAreaAcres"] == 4.1
    assert data["differenceAcres"] == 1.1
    assert data["differencePercentage"] == 21.15
    assert data["status"] == "MISMATCH"

def test_area_consistency_minor_mismatch_case_b(client, db_session):
    """Test B: 5.0 declared / 4.4 boundary -> MINOR_MISMATCH (12.00%)"""
    claim_id = create_farmer_and_claim(client, 5.0)
    set_field_boundary(client, claim_id, boundary_area_acres=4.4, db_session=db_session)

    res = client.get(f"/api/claims/{claim_id}/analysis/area-consistency")
    assert res.status_code == 200
    data = res.json()
    assert data["declaredAreaAcres"] == 5.0
    assert data["boundaryAreaAcres"] == 4.4
    assert data["differenceAcres"] == 0.6
    assert data["differencePercentage"] == 12.00
    assert data["status"] == "MINOR_MISMATCH"

def test_area_consistency_consistent_case_c(client, db_session):
    """Test C: 5.0 declared / 4.9 boundary -> CONSISTENT (2.00%)"""
    claim_id = create_farmer_and_claim(client, 5.0)
    set_field_boundary(client, claim_id, boundary_area_acres=4.9, db_session=db_session)

    res = client.get(f"/api/claims/{claim_id}/analysis/area-consistency")
    assert res.status_code == 200
    data = res.json()
    assert data["declaredAreaAcres"] == 5.0
    assert data["boundaryAreaAcres"] == 4.9
    assert data["differenceAcres"] == 0.1
    assert data["differencePercentage"] == 2.00
    assert data["status"] == "CONSISTENT"

def test_area_consistency_4_8_boundary_case(client, db_session):
    """Test 5.0 declared / 4.8 boundary -> 4.00% diff -> CONSISTENT"""
    claim_id = create_farmer_and_claim(client, 5.0)
    set_field_boundary(client, claim_id, boundary_area_acres=4.8, db_session=db_session)

    res = client.get(f"/api/claims/{claim_id}/analysis/area-consistency")
    assert res.status_code == 200
    data = res.json()
    assert data["declaredAreaAcres"] == 5.0
    assert data["boundaryAreaAcres"] == 4.8
    assert data["differenceAcres"] == 0.2
    assert data["differencePercentage"] == 4.00
    assert data["status"] == "CONSISTENT"

def test_area_consistency_missing_claim_case_d(client):
    """Test D: Missing claim -> 404"""
    res = client.get("/api/claims/CLM-9999-999999/analysis/area-consistency")
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()

def test_area_consistency_missing_boundary_case_e(client):
    """Test E: Missing boundary -> 400"""
    claim_id = create_farmer_and_claim(client, 5.0)
    res = client.get(f"/api/claims/{claim_id}/analysis/area-consistency")
    assert res.status_code == 400
    assert "field boundary" in res.json()["detail"].lower()
