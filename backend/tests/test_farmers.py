def test_farmer_registration(client):
    payload = {
        "name": "Ravi Kumar",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Example Village"
    }
    response = client.post("/api/farmers", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert data["farmerId"].startswith("FAR-2026-")

def test_duplicate_farmer_phone(client):
    payload = {
        "name": "Ravi Kumar",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Example Village"
    }
    response1 = client.post("/api/farmers", json=payload)
    assert response1.status_code == 201

    response2 = client.post("/api/farmers", json=payload)
    assert response2.status_code == 400
    assert "already registered" in response2.json()["detail"]

def test_invalid_phone_number(client):
    payload = {
        "name": "Invalid Phone",
        "phone": "12345",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Example Village"
    }
    response = client.post("/api/farmers", json=payload)
    assert response.status_code == 422
