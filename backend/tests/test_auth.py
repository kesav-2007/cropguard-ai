import pytest

def test_successful_registration(client):
    payload = {
        "name": "Srinivas Rao",
        "phone": "9123456780",
        "email": "srinivas@example.com",
        "password": "Password123!",
        "role": "FARMER",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    }
    res = client.post("/api/auth/register", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "Srinivas Rao"
    assert data["role"] == "FARMER"
    assert data["userId"].startswith("USR-2026-")
    assert data["farmerId"].startswith("FAR-2026-")

def test_duplicate_registration(client):
    payload = {
        "name": "Srinivas Rao",
        "phone": "9123456781",
        "email": "dup@example.com",
        "password": "Password123!",
        "role": "FARMER"
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    res2 = client.post("/api/auth/register", json=payload)
    assert res2.status_code == 400
    assert "already registered" in res2.json()["detail"].lower()

def test_successful_login(client):
    reg_payload = {
        "name": "Login Test User",
        "phone": "9123456782",
        "password": "SecretPassword123",
        "role": "FARMER"
    }
    client.post("/api/auth/register", json=reg_payload)

    login_payload = {
        "username": "9123456782",
        "password": "SecretPassword123"
    }
    res = client.post("/api/auth/login", json=login_payload)
    assert res.status_code == 200
    data = res.json()
    assert "accessToken" in data
    assert data["tokenType"] == "bearer"
    assert data["user"]["phone"] == "9123456782"

def test_wrong_password(client):
    reg_payload = {
        "name": "Wrong Password User",
        "phone": "9123456783",
        "password": "CorrectPassword123",
        "role": "FARMER"
    }
    client.post("/api/auth/register", json=reg_payload)

    res = client.post("/api/auth/login", json={
        "username": "9123456783",
        "password": "WrongPassword123"
    })
    assert res.status_code == 401

def test_expired_or_invalid_token(client):
    res = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid_token_123"})
    assert res.status_code == 401

def test_get_me_profile(client):
    reg_payload = {
        "name": "Profile User",
        "phone": "9123456784",
        "password": "ProfilePassword123",
        "role": "FARMER"
    }
    client.post("/api/auth/register", json=reg_payload)
    l_res = client.post("/api/auth/login", json={
        "username": "9123456784",
        "password": "ProfilePassword123"
    })
    token = l_res.json()["accessToken"]

    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    data = res.json()
    assert data["phone"] == "9123456784"
    assert data["name"] == "Profile User"

def test_officer_and_admin_registration(client):
    res_off = client.post("/api/auth/register", json={
        "name": "Officer Venkat",
        "email": "officer.venkat@ap.gov.in",
        "password": "OfficerPass123!",
        "role": "OFFICER"
    })
    assert res_off.status_code == 201
    assert res_off.json()["role"] == "OFFICER"

    res_adm = client.post("/api/auth/register", json={
        "name": "Admin Admin",
        "email": "admin@ap.gov.in",
        "password": "AdminPass123!",
        "role": "ADMIN"
    })
    assert res_adm.status_code == 201
    assert res_adm.json()["role"] == "ADMIN"
