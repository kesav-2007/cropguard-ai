import pytest

def create_user_and_token(client, name, phone, role, farmer_id=None):
    res_reg = client.post("/api/auth/register", json={
        "name": name,
        "phone": phone,
        "password": "Password123!",
        "role": role,
        "farmerId": farmer_id
    })
    data_reg = res_reg.json()
    fid = data_reg.get("farmerId") or farmer_id

    res_log = client.post("/api/auth/login", json={
        "username": phone,
        "password": "Password123!"
    })
    token = res_log.json()["accessToken"]
    return token, fid

def test_farmer_ownership_and_cross_access_denial(client):
    # Register Farmer A
    token_a, farmer_id_a = create_user_and_token(client, "Farmer A", "9000000001", "FARMER")
    # Register Farmer B
    token_b, farmer_id_b = create_user_and_token(client, "Farmer B", "9000000002", "FARMER")

    # Farmer A creates a claim
    res_c = client.post("/api/claims", json={
        "farmerId": farmer_id_a,
        "surveyNumber": "AUTH/101",
        "crop": "Paddy",
        "cultivatedAreaAcres": 3.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }, headers={"Authorization": f"Bearer {token_a}"})
    claim_id_a = res_c.json()["claimId"]

    # Farmer A accesses own claim -> 200
    res_own = client.get(f"/api/claims/{claim_id_a}", headers={"Authorization": f"Bearer {token_a}"})
    assert res_own.status_code == 200

    # Farmer B attempts to access Farmer A's claim -> 403 Forbidden
    res_cross = client.get(f"/api/claims/{claim_id_a}", headers={"Authorization": f"Bearer {token_b}"})
    assert res_cross.status_code == 403
    assert "FORBIDDEN" in res_cross.json()["detail"] or "permission" in res_cross.json()["detail"].lower()

def test_farmer_cross_report_pdf_access_denial(client):
    token_a, farmer_id_a = create_user_and_token(client, "Farmer A2", "9000000003", "FARMER")
    token_b, farmer_id_b = create_user_and_token(client, "Farmer B2", "9000000004", "FARMER")

    res_c = client.post("/api/claims", json={
        "farmerId": farmer_id_a,
        "surveyNumber": "AUTH/102",
        "crop": "Paddy",
        "cultivatedAreaAcres": 2.5,
        "damageType": "Pest",
        "damageDate": "2026-08-12"
    }, headers={"Authorization": f"Bearer {token_a}"})
    claim_id_a = res_c.json()["claimId"]

    # Farmer B attempts to download Farmer A's PDF report -> 403
    res_pdf = client.get(f"/api/claims/{claim_id_a}/report/pdf", headers={"Authorization": f"Bearer {token_b}"})
    assert res_pdf.status_code == 403

def test_farmer_cross_payment_access_denial(client):
    token_a, farmer_id_a = create_user_and_token(client, "Farmer A3", "9000000005", "FARMER")
    token_b, farmer_id_b = create_user_and_token(client, "Farmer B3", "9000000006", "FARMER")

    res_c = client.post("/api/claims", json={
        "farmerId": farmer_id_a,
        "surveyNumber": "AUTH/103",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }, headers={"Authorization": f"Bearer {token_a}"})
    claim_id_a = res_c.json()["claimId"]

    # Farmer B attempts to view Farmer A's payment -> 403
    res_pay = client.get(f"/api/claims/{claim_id_a}/payment", headers={"Authorization": f"Bearer {token_b}"})
    assert res_pay.status_code == 403

def test_farmer_calling_officer_endpoints_denial(client):
    token_f, farmer_id_f = create_user_and_token(client, "Farmer Ordinary", "9000000007", "FARMER")

    res_c = client.post("/api/claims", json={
        "farmerId": farmer_id_f,
        "surveyNumber": "AUTH/104",
        "crop": "Paddy",
        "cultivatedAreaAcres": 3.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }, headers={"Authorization": f"Bearer {token_f}"})
    claim_id = res_c.json()["claimId"]

    # Farmer tries officer verification -> 403
    res_ver = client.post(f"/api/claims/{claim_id}/verification", json={
        "verifiedAffectedAreaAcres": 2.5,
        "verifiedDamagePercent": 60.0
    }, headers={"Authorization": f"Bearer {token_f}"})
    assert res_ver.status_code == 403

    # Farmer tries payout calculation -> 403
    res_calc = client.post(f"/api/claims/{claim_id}/payout/calculate", headers={"Authorization": f"Bearer {token_f}"})
    assert res_calc.status_code == 403

    # Farmer tries payout approval -> 403
    res_app = client.post(f"/api/claims/{claim_id}/payout/approve", headers={"Authorization": f"Bearer {token_f}"})
    assert res_app.status_code == 403

def test_officer_calling_admin_endpoint_denial(client):
    token_off, _ = create_user_and_token(client, "Officer User", "9000000008", "OFFICER")

    # Officer calling admin users -> 403
    res_users = client.get("/api/admin/users", headers={"Authorization": f"Bearer {token_off}"})
    assert res_users.status_code == 403

def test_admin_full_access(client):
    token_adm, _ = create_user_and_token(client, "Admin Super", "9000000009", "ADMIN")

    res_users = client.get("/api/admin/users", headers={"Authorization": f"Bearer {token_adm}"})
    assert res_users.status_code == 200

    res_payments = client.get("/api/admin/payments", headers={"Authorization": f"Bearer {token_adm}"})
    assert res_payments.status_code == 200

    res_audit = client.get("/api/admin/audit-logs", headers={"Authorization": f"Bearer {token_adm}"})
    assert res_audit.status_code == 200
