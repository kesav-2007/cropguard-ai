import io
import datetime
import jwt
import pytest

from app.config import settings
from app.services.auth_service import hash_password, create_access_token
from app.models.user import User

def register_user(client, name, phone, role, farmer_id=None, is_active=True):
    res = client.post("/api/auth/register", json={
        "name": name,
        "phone": phone,
        "password": "Password123!",
        "role": role,
        "farmerId": farmer_id,
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    data = res.json()
    user_id = data.get("userId")
    token = create_access_token(data={"user_id": user_id, "role": role, "sub": user_id})
    return token, user_id, data.get("farmerId") or farmer_id

def create_claim_via_api(client, token, farmer_id, survey="101/A"):
    res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": survey,
        "crop": "Paddy",
        "cultivatedAreaAcres": 5.0,
        "damageType": "Flood",
        "damageDate": "2026-08-05"
    }, headers={"Authorization": f"Bearer {token}"})
    cid = res.json()["claimId"]
    # Add field boundary
    client.post(f"/api/claims/{cid}/field-boundary", json={
        "geometry": {
            "type": "Polygon",
            "coordinates": [[[81.0, 16.5], [81.01, 16.5], [81.01, 16.51], [81.0, 16.51], [81.0, 16.5]]]
        }
    })
    return cid

# 1. Expired JWT rejected
def test_1_expired_jwt_rejected(client):
    expired_token = create_access_token(
        data={"user_id": "USR-EXP", "role": "FARMER", "sub": "USR-EXP"},
        expires_delta=datetime.timedelta(seconds=-10)
    )
    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert res.status_code == 401
    assert "expired" in res.json()["detail"].lower()

# 2. Invalid JWT rejected
def test_2_invalid_jwt_rejected(client):
    invalid_token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.invalidpayload.signature"
    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {invalid_token}"})
    assert res.status_code == 401

# 3. Inactive user rejected
def test_3_inactive_user_rejected(client, db_session):
    tok, uid, _ = register_user(client, "Inactive User", "9998887770", "FARMER")
    u = db_session.query(User).filter(User.user_id == uid).first()
    u.is_active = False
    db_session.commit()

    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {tok}"})
    assert res.status_code == 401

# 4. Farmer cannot access another farmer's claim
def test_4_farmer_cross_claim_access_denied(client):
    tok1, _, fid1 = register_user(client, "Farmer A101", "9111111111", "FARMER")
    tok2, _, fid2 = register_user(client, "Farmer A102", "9222222222", "FARMER")
    cid2 = create_claim_via_api(client, tok2, fid2, survey="SEC/102")

    res = client.get(f"/api/farmer/claims/{cid2}/status", headers={"Authorization": f"Bearer {tok1}"})
    assert res.status_code == 403

# 5. Farmer cannot approve payout
def test_5_farmer_cannot_approve_payout(client):
    tok1, _, fid1 = register_user(client, "Farmer A103", "9333333333", "FARMER")
    cid1 = create_claim_via_api(client, tok1, fid1, survey="SEC/103")

    res = client.post(
        f"/api/claims/{cid1}/payout/approve",
        headers={"Authorization": f"Bearer {tok1}"},
        json={"officerId": "HACKER", "approvalRemarks": "Self approve"}
    )
    assert res.status_code == 403

# 6. Farmer cannot initiate payment
def test_6_farmer_cannot_initiate_payment(client):
    tok1, _, fid1 = register_user(client, "Farmer A104", "9444444444", "FARMER")
    cid1 = create_claim_via_api(client, tok1, fid1, survey="SEC/104")

    res = client.post(f"/api/claims/{cid1}/payment/initiate", headers={"Authorization": f"Bearer {tok1}"})
    assert res.status_code == 403

# 7. Officer cannot access admin-only endpoints
def test_7_officer_cannot_access_admin_endpoints(client):
    tok_off, _, _ = register_user(client, "Officer User201", "9555555555", "OFFICER")
    res = client.get("/api/admin/users", headers={"Authorization": f"Bearer {tok_off}"})
    assert res.status_code == 403

# 8. Unauthorized report access rejected
def test_8_unauthorized_report_pdf_access_rejected(client):
    tok1, _, fid1 = register_user(client, "Farmer A105", "9105050505", "FARMER")
    tok2, _, fid2 = register_user(client, "Farmer A106", "9106060606", "FARMER")
    cid2 = create_claim_via_api(client, tok2, fid2, survey="SEC/106")

    res = client.get(f"/api/claims/{cid2}/report/pdf", headers={"Authorization": f"Bearer {tok1}"})
    assert res.status_code == 403

# 9. Malicious upload filename rejected/sanitized
def test_9_malicious_upload_filename_rejected(client):
    tok_off, _, _ = register_user(client, "Officer Drone1", "9666666666", "OFFICER")
    tok1, _, fid1 = register_user(client, "Farmer A107", "9107070707", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/107")

    png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
    files = {"file": ("script.py.png.exe", io.BytesIO(png_bytes), "image/png")}
    res = client.post(
        f"/api/claims/{cid}/drone/upload",
        headers={"Authorization": f"Bearer {tok_off}"},
        files=files
    )
    assert res.status_code == 400
    assert "suspicious" in res.json()["detail"].lower()

# 10. Invalid file signature rejected
def test_10_invalid_file_signature_rejected(client):
    tok_off, _, _ = register_user(client, "Officer Drone2", "9777777777", "OFFICER")
    tok1, _, fid1 = register_user(client, "Farmer A108", "9108080808", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/108")

    fake_png_bytes = b"NOT_A_REAL_PNG_FILE_CONTENT"
    files = {"file": ("sample.png", io.BytesIO(fake_png_bytes), "image/png")}
    res = client.post(
        f"/api/claims/{cid}/drone/upload",
        headers={"Authorization": f"Bearer {tok_off}"},
        files=files
    )
    assert res.status_code == 400
    assert "signature" in res.json()["detail"].lower() or "corrupted" in res.json()["detail"].lower()

# 11. Oversized upload rejected
def test_11_oversized_upload_rejected(client):
    tok_off, _, _ = register_user(client, "Officer Drone3", "9888888888", "OFFICER")
    tok1, _, fid1 = register_user(client, "Farmer A109", "9109090909", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/109")

    old_max = settings.DRONE_MAX_UPLOAD_MB
    settings.DRONE_MAX_UPLOAD_MB = 0  # 0 MB limit for testing
    try:
        png_bytes = b"\x89PNG\r\n\x1a\n" + b"A" * 1024
        files = {"file": ("large.png", io.BytesIO(png_bytes), "image/png")}
        res = client.post(
            f"/api/claims/{cid}/drone/upload",
            headers={"Authorization": f"Bearer {tok_off}"},
            files=files
        )
        assert res.status_code == 400
        assert "exceeds" in res.json()["detail"].lower()
    finally:
        settings.DRONE_MAX_UPLOAD_MB = old_max

# 12. Gemini cannot modify payout
def test_12_gemini_cannot_modify_payout(client):
    from app.services.ai.gemini_provider import GeminiProvider
    provider = GeminiProvider()
    res = provider.evaluate_claim_evidence({"claimId": "CLM-101", "crop": "Paddy"})
    dict_res = res.model_dump()
    assert "estimatedPayout" not in dict_res
    assert "approved" not in dict_res
    assert "status" not in dict_res

# 13. Gemini cannot approve claim
def test_13_gemini_cannot_approve_claim(client):
    tok1, _, fid1 = register_user(client, "Farmer A110", "9110101010", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/110")

    res = client.post(f"/api/claims/{cid}/analysis/ai")
    assert res.status_code == 200
    data = res.json()
    assert "disclaimer" in data
    assert "Human Review Required" in data["disclaimer"]

# 14. Duplicate payment prevented
def test_14_duplicate_payment_prevented(client):
    tok_off, _, _ = register_user(client, "Officer Pay1", "9120202020", "OFFICER")
    tok_adm, _, _ = register_user(client, "Admin Pay1", "9130303030", "ADMIN")
    tok1, _, fid1 = register_user(client, "Farmer Pay1", "9140404040", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/114")

    # Create insurance policy for Eluru district Paddy
    client.post("/api/policies", json={
        "policyCode": "AP-PMFBY-2026-PADDY",
        "state": "Andhra Pradesh",
        "district": "Eluru",
        "crop": "Paddy",
        "season": "Kharif 2026",
        "sumInsuredPerAcre": 25000.0,
        "maximumEligibleDamagePercent": 100.0,
        "minimumDamagePercent": 10.0,
        "effectiveFrom": "2026-06-01",
        "effectiveTo": "2026-11-30",
        "isActive": True
    }, headers={"Authorization": f"Bearer {tok_adm}"})

    # Record officer verification & calculate/approve payout
    client.post(f"/api/claims/{cid}/verification", json={
        "verifiedAffectedAreaAcres": 3.0,
        "verifiedDamagePercent": 60.0
    }, headers={"Authorization": f"Bearer {tok_off}"})

    client.post(f"/api/claims/{cid}/payout/calculate", headers={"Authorization": f"Bearer {tok_off}"})
    client.post(f"/api/claims/{cid}/payout/approve", headers={"Authorization": f"Bearer {tok_off}"}, json={"officerId": "OFFICER-101", "approvalRemarks": "Approved"})

    # First initiate payment
    res1 = client.post(f"/api/claims/{cid}/payment/initiate", headers={"Authorization": f"Bearer {tok_adm}"})
    assert res1.status_code in (200, 201)

    # Second initiate attempt should return existing pending tx without creating duplicate
    res2 = client.post(f"/api/claims/{cid}/payment/initiate", headers={"Authorization": f"Bearer {tok_adm}"})
    assert res2.status_code in (200, 201)
    assert res1.json()["paymentId"] == res2.json()["paymentId"]

# 15. Invalid payment state transition rejected
def test_15_invalid_payment_state_transition_rejected(client):
    tok_adm, _, _ = register_user(client, "Admin Pay2", "9150505050", "ADMIN")
    tok1, _, fid1 = register_user(client, "Farmer Pay2", "9160606060", "FARMER")
    cid = create_claim_via_api(client, tok1, fid1, survey="SEC/115")

    res = client.post(f"/api/claims/{cid}/payment/initiate", headers={"Authorization": f"Bearer {tok_adm}"})
    assert res.status_code == 400
    assert "officer" in res.json()["detail"].lower() or "not approved" in res.json()["detail"].lower()

# 16. Health endpoint works
def test_16_health_endpoint_works(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

# 17. Readiness endpoint works
def test_17_readiness_endpoint_works(client):
    res = client.get("/api/readiness")
    assert res.status_code == 200
    assert res.json()["status"] == "ready"

# 18. Secrets are not returned by APIs
def test_18_secrets_not_exposed_by_apis(client):
    res = client.get("/api/readiness")
    json_str = str(res.json()).lower()
    assert "password" not in json_str
    assert "jwt_secret" not in json_str
    assert "copernicus_client_secret" not in json_str

# 19. Production errors do not expose stack traces
def test_19_production_error_sanitization(client, monkeypatch):
    monkeypatch.setattr(settings, "APP_ENV", "production")
    from app.main import app

    @app.get("/api/test-trigger-500")
    def trigger_500():
        raise RuntimeError("Secret Internal Database Crash Details!")

    res = client.get("/api/test-trigger-500")
    assert res.status_code == 500
    data = res.json()
    assert data["success"] is False
    assert data["error"] == "Internal server error"
    assert "requestId" in data
    assert "Secret Internal Database Crash Details!" not in str(data)

# 20. Audit event created for security operations
def test_20_security_audit_event_logged(client, db_session):
    from app.services.audit_service import record_security_audit_event
    ev = record_security_audit_event(
        db_session,
        event_type="UNAUTHORIZED_ACCESS",
        actor_id="HACKER_IP",
        actor_role="ANONYMOUS",
        claim_id="CLM-SEC-102",
        details={"attempt": "SQL injection", "password": "MustBeRedacted"}
    )
    assert ev.id is not None
    assert ev.action == "UNAUTHORIZED_ACCESS"
    assert "MustBeRedacted" not in ev.details_json
    assert "[REDACTED]" in ev.details_json
