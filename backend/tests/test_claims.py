def register_test_farmer(client, phone="9876543210"):
    payload = {
        "name": "Test Farmer",
        "phone": phone,
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    }
    res = client.post("/api/farmers", json=payload)
    return res.json()["farmerId"]

def test_claim_creation_and_retrieval(client):
    farmer_id = register_test_farmer(client, "9876543210")
    
    claim_payload = {
        "farmerId": farmer_id,
        "surveyNumber": "123/4",
        "crop": "Paddy",
        "cultivatedAreaAcres": 5.2,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }
    response = client.post("/api/claims", json=claim_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    claim_id = data["claimId"]
    assert claim_id.startswith("CLM-2026-")
    assert data["status"] == "REGISTERED"

    # Get claim detail
    get_res = client.get(f"/api/claims/{claim_id}")
    assert get_res.status_code == 200
    claim_data = get_res.json()
    assert claim_data["claim_id"] == claim_id
    assert claim_data["crop"] == "Paddy"

    # Get farmer claims
    farmer_claims_res = client.get(f"/api/farmers/{farmer_id}/claims")
    assert farmer_claims_res.status_code == 200
    assert len(farmer_claims_res.json()) == 1

def test_invalid_crop(client):
    farmer_id = register_test_farmer(client, "9876543211")
    payload = {
        "farmerId": farmer_id,
        "surveyNumber": "123/4",
        "crop": "Wheat",  # Not in supported AP crop list
        "cultivatedAreaAcres": 5.2,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }
    res = client.post("/api/claims", json=payload)
    assert res.status_code == 422

def test_invalid_damage_type(client):
    farmer_id = register_test_farmer(client, "9876543212")
    payload = {
        "farmerId": farmer_id,
        "surveyNumber": "123/4",
        "crop": "Paddy",
        "cultivatedAreaAcres": 5.2,
        "damageType": "Earthquake",  # Not in supported damage types
        "damageDate": "2026-08-10"
    }
    res = client.post("/api/claims", json=payload)
    assert res.status_code == 422

def test_invalid_area(client):
    farmer_id = register_test_farmer(client, "9876543213")
    payload = {
        "farmerId": farmer_id,
        "surveyNumber": "123/4",
        "crop": "Paddy",
        "cultivatedAreaAcres": -2.0,  # Negative acreage
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }
    res = client.post("/api/claims", json=payload)
    assert res.status_code == 422
