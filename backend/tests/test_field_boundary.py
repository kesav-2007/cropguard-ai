import pytest

def register_test_claim(client):
    f_res = client.post("/api/farmers", json={
        "name": "GIS Test Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json().get("farmer_id") or f_res.json().get("farmerId")

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "88/A",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    })
    return c_res.json()["claimId"]

def test_create_and_retrieve_field_boundary(client):
    claim_id = register_test_claim(client)

    payload = {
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
    }

    # Save boundary
    res = client.post(f"/api/claims/{claim_id}/field-boundary", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["claimId"] == claim_id
    assert data["areaAcres"] > 0

    # Get saved boundary
    get_res = client.get(f"/api/claims/{claim_id}/field-boundary")
    assert get_res.status_code == 200
    get_data = get_res.json()
    assert get_data["areaAcres"] == data["areaAcres"]

    # Delete boundary
    del_res = client.delete(f"/api/claims/{claim_id}/field-boundary")
    assert del_res.status_code == 200

    # Verify deleted
    get_after_del = client.get(f"/api/claims/{claim_id}/field-boundary")
    assert get_after_del.status_code == 404

def test_invalid_unclosed_polygon(client):
    claim_id = register_test_claim(client)
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [81.2580, 16.8040],
                    [81.2590, 16.8040],
                    [81.2590, 16.8050],
                    [81.2580, 16.8050]  # Missing closing point
                ]
            ]
        }
    }
    res = client.post(f"/api/claims/{claim_id}/field-boundary", json=payload)
    assert res.status_code == 422

def test_invalid_coordinates_out_of_bounds(client):
    claim_id = register_test_claim(client)
    payload = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [
                    [281.2580, 16.8040],  # Invalid longitude > 180
                    [81.2590, 16.8040],
                    [81.2590, 16.8050],
                    [81.2580, 16.8050],
                    [281.2580, 16.8040]
                ]
            ]
        }
    }
    res = client.post(f"/api/claims/{claim_id}/field-boundary", json=payload)
    assert res.status_code == 422
