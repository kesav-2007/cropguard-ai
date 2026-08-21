import pytest
from app.config import settings
from app.services.payment_processor import execute_simulated_payment
from app.services.sms_service import generate_sms_template
from app.services.ivr_service import process_ivr_input
from app.services.ai.gemini_provider import GeminiProvider

def setup_approved_claim_for_payment(client, survey="600/PAYMENT"):
    farmer_payload = {
        "farmerId": "FAR-2026-000001",
        "name": "Ravi Kumar",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    }
    client.post("/api/farmers", json=farmer_payload)

    claim_payload = {
        "farmerId": "FAR-2026-000001",
        "surveyNumber": survey,
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.5,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    }
    res_c = client.post("/api/claims", json=claim_payload)
    data = res_c.json()
    claim_id = data.get("claim_id") or data.get("claimId")

    client.post("/api/policies", json={
        "policyCode": f"POL-PAY-{survey.replace('/', '_')}",
        "sumInsuredPerAcre": 25000.0
    })

    client.post(f"/api/claims/{claim_id}/verification", json={
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0
    })

    client.post(f"/api/claims/{claim_id}/payout/calculate")
    client.post(f"/api/claims/{claim_id}/payout/approve")

    return claim_id

def test_1_create_payment_for_approved_claim(client):
    claim_id = setup_approved_claim_for_payment(client, survey="601/CREATE")
    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.status_code == 201
    data = res.json()
    assert data["claimId"] == claim_id
    assert data["amount"] == 73125.0
    assert data["status"] == "PAYMENT_PENDING"
    assert data["paymentId"].startswith("PAY-2026-")

def test_2_reject_payment_for_unapproved_claim(client):
    farmer_payload = {
        "farmerId": "FAR-2026-000001",
        "name": "Ravi Kumar",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    }
    client.post("/api/farmers", json=farmer_payload)

    res_c = client.post("/api/claims", json={
        "farmerId": "FAR-2026-000001",
        "surveyNumber": "602/UNAPP",
        "crop": "Paddy",
        "cultivatedAreaAcres": 3.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    })
    claim_id = res_c.json().get("claim_id") or res_c.json().get("claimId")

    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.status_code == 400
    assert "NOT_ELIGIBLE" in res.json()["detail"] or "must be approved" in res.json()["detail"].lower()

def test_3_reject_payment_for_rejected_claim(client):
    claim_id = setup_approved_claim_for_payment(client, survey="603/REJCLAIM")
    client.patch(f"/api/claims/{claim_id}/status", json={"status": "REJECTED"})

    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.status_code == 400

def test_4_prevent_duplicate_payment(client):
    claim_id = setup_approved_claim_for_payment(client, survey="604/DUP")
    res1 = client.post(f"/api/claims/{claim_id}/payment/create")
    res2 = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res1.status_code == 201
    assert res2.status_code in [200, 201]
    assert res1.json()["paymentId"] == res2.json()["paymentId"]

def test_5_process_payment_successfully(client):
    claim_id = setup_approved_claim_for_payment(client, survey="605/PROC")
    client.post(f"/api/claims/{claim_id}/payment/create")

    res = client.post(f"/api/claims/{claim_id}/payment/process")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "PAYMENT_PROCESSED"
    assert data["transactionReference"].startswith("SIM-TXN-2026-")

def test_6_prevent_double_processing(client):
    claim_id = setup_approved_claim_for_payment(client, survey="606/DOUBLE")
    client.post(f"/api/claims/{claim_id}/payment/create")
    res1 = client.post(f"/api/claims/{claim_id}/payment/process")
    assert res1.status_code == 200

    res2 = client.post(f"/api/claims/{claim_id}/payment/process")
    assert res2.status_code == 400
    assert "ALREADY_PROCESSED" in res2.json()["detail"] or "already been processed" in res2.json()["detail"].lower()

def test_7_simulate_payment_failure(client, monkeypatch):
    monkeypatch.setattr(settings, "PAYMENT_SIMULATION_MODE", "failure")
    claim_id = setup_approved_claim_for_payment(client, survey="607/FAIL")
    client.post(f"/api/claims/{claim_id}/payment/create")

    res = client.post(f"/api/claims/{claim_id}/payment/process")
    assert res.status_code == 200
    assert res.json()["status"] == "PAYMENT_FAILED"

def test_8_retry_failed_payment(client, monkeypatch):
    monkeypatch.setattr(settings, "PAYMENT_SIMULATION_MODE", "failure")
    claim_id = setup_approved_claim_for_payment(client, survey="608/RETRY")
    p_create = client.post(f"/api/claims/{claim_id}/payment/create").json()
    payment_id = p_create["paymentId"]
    client.post(f"/api/claims/{claim_id}/payment/process")

    monkeypatch.setattr(settings, "PAYMENT_SIMULATION_MODE", "success")
    res_retry = client.post(f"/api/payments/{payment_id}/retry")
    assert res_retry.status_code == 200
    assert res_retry.json()["status"] == "PAYMENT_PROCESSED"

def test_9_cancel_pending_payment(client):
    claim_id = setup_approved_claim_for_payment(client, survey="609/CANCEL")
    p_create = client.post(f"/api/claims/{claim_id}/payment/create").json()
    payment_id = p_create["paymentId"]

    res = client.post(f"/api/payments/{payment_id}/cancel")
    assert res.status_code == 200
    assert res.json()["status"] == "CANCELLED"

def test_10_reject_cancellation_after_processing(client):
    claim_id = setup_approved_claim_for_payment(client, survey="610/NOCANCEL")
    p_create = client.post(f"/api/claims/{claim_id}/payment/create").json()
    payment_id = p_create["paymentId"]
    client.post(f"/api/claims/{claim_id}/payment/process")

    res = client.post(f"/api/payments/{payment_id}/cancel")
    assert res.status_code == 400

def test_11_verify_payment_amount_comes_from_payout_engine(client):
    claim_id = setup_approved_claim_for_payment(client, survey="611/EXACTAMT")
    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.json()["amount"] == 73125.0

def test_12_verify_payment_amount_cannot_exceed_approved_payout(client):
    claim_id = setup_approved_claim_for_payment(client, survey="612/LIMIT")
    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.json()["amount"] <= 73125.0

def test_13_verify_payment_amount_cannot_be_negative(client):
    claim_id = setup_approved_claim_for_payment(client, survey="613/NONNEG")
    res = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res.json()["amount"] > 0

def test_14_verify_audit_event_payment_created(client):
    claim_id = setup_approved_claim_for_payment(client, survey="614/AUDITCR")
    client.post(f"/api/claims/{claim_id}/payment/create")

    res = client.get(f"/api/claims/{claim_id}/audit-trail")
    actions = [ev["action"] for ev in res.json()]
    assert "PAYMENT_CREATED" in actions

def test_15_verify_audit_event_payment_processed(client):
    claim_id = setup_approved_claim_for_payment(client, survey="615/AUDITPR")
    client.post(f"/api/claims/{claim_id}/payment/create")
    client.post(f"/api/claims/{claim_id}/payment/process")

    res = client.get(f"/api/claims/{claim_id}/audit-trail")
    actions = [ev["action"] for ev in res.json()]
    assert "PAYMENT_PROCESSED" in actions

def test_16_verify_audit_event_payment_failed(client, monkeypatch):
    monkeypatch.setattr(settings, "PAYMENT_SIMULATION_MODE", "failure")
    claim_id = setup_approved_claim_for_payment(client, survey="616/AUDITFL")
    client.post(f"/api/claims/{claim_id}/payment/create")
    client.post(f"/api/claims/{claim_id}/payment/process")

    res = client.get(f"/api/claims/{claim_id}/audit-trail")
    actions = [ev["action"] for ev in res.json()]
    assert "PAYMENT_FAILED" in actions

def test_17_verify_sms_notification():
    tpl_proc = generate_sms_template("PAYMENT_PROCESSED", "CLM-2026-000001", payout_amount=73125.0)
    assert "CLM-2026-000001" in tpl_proc
    assert "processed" in tpl_proc.lower()

def test_18_verify_ivr_payment_status(client):
    claim_id = setup_approved_claim_for_payment(client, survey="618/IVRPAY")
    client.post(f"/api/claims/{claim_id}/payment/create")
    client.post(f"/api/claims/{claim_id}/payment/process")

    r1 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "2"})
    s_id = r1.json()["sessionId"]

    r2 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": claim_id, "sessionId": s_id})
    msg = r2.json()["message"]
    assert "73125" in msg or "processed" in msg.lower()

def test_19_verify_farmer_payment_status_api(client):
    claim_id = setup_approved_claim_for_payment(client, survey="619/FARMERPAY")
    client.post(f"/api/claims/{claim_id}/payment/create")
    client.post(f"/api/claims/{claim_id}/payment/process")

    res = client.get(f"/api/farmer/claims/{claim_id}/status")
    assert res.status_code == 200
    data = res.json()
    assert data["paymentStatus"] == "PAYMENT_PROCESSED"
    assert data["transactionReference"].startswith("SIM-TXN-2026-")

def test_20_verify_payment_receipt_pdf(client):
    claim_id = setup_approved_claim_for_payment(client, survey="620/RECEIPT")
    client.post(f"/api/claims/{claim_id}/payment/create")
    client.post(f"/api/claims/{claim_id}/payment/process")

    res = client.get(f"/api/claims/{claim_id}/payment/receipt")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF-1.")

def test_21_verify_gemini_cannot_modify_payment():
    provider = GeminiProvider()
    ai_resp = provider.evaluate_claim_evidence({"claimId": "CLM-2026-000001", "crop": "Paddy"})
    assert not hasattr(ai_resp, "paymentStatus")
    assert not hasattr(ai_resp, "transactionReference")

def test_22_verify_rejected_claim_cannot_receive_payment(client):
    claim_id = setup_approved_claim_for_payment(client, survey="622/NOFUNDS")
    client.patch(f"/api/claims/{claim_id}/status", json={"status": "REJECTED"})

    res_cr = client.post(f"/api/claims/{claim_id}/payment/create")
    assert res_cr.status_code == 400

    res_pr = client.post(f"/api/claims/{claim_id}/payment/process")
    assert res_pr.status_code == 400
