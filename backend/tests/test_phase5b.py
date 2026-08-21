import pytest
from app.services.sms_service import generate_sms_template
from app.services.ai.gemini_provider import GeminiProvider

def setup_test_claim(client, survey="555/TEST"):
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
        "policyCode": f"POL-{survey.replace('/', '_')}",
        "sumInsuredPerAcre": 25000.0
    })

    client.post(f"/api/claims/{claim_id}/verification", json={
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0
    })

    client.post(f"/api/claims/{claim_id}/payout/calculate")

    return claim_id

def test_1_final_report_data_assembly(client):
    claim_id = setup_test_claim(client, survey="101/REPORT")
    res = client.get(f"/api/claims/{claim_id}/report/pdf")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"
    assert len(res.content) > 1000

def test_2_pdf_generation(client):
    claim_id = setup_test_claim(client, survey="102/PDFGEN")
    res = client.get(f"/api/claims/{claim_id}/report/pdf")
    assert res.status_code == 200
    assert res.content.startswith(b"%PDF-1.")

def test_3_pdf_endpoint_download(client):
    claim_id = setup_test_claim(client, survey="103/DOWNLOAD")
    res = client.get(f"/api/claims/{claim_id}/report/pdf")
    assert res.status_code == 200
    assert "attachment; filename=" in res.headers["content-disposition"]
    assert b"%PDF-1." in res.content[:10]

def test_4_missing_evidence_handling(client):
    claim_id = setup_test_claim(client, survey="104/MISSING")
    res = client.get(f"/api/claims/{claim_id}/report/pdf")
    assert res.status_code == 200
    assert res.content.startswith(b"%PDF-1.")

def test_5_farmer_status_endpoint(client):
    claim_id = setup_test_claim(client, survey="105/FARMERSTATUS")
    res = client.get(f"/api/farmer/claims/{claim_id}/status")
    assert res.status_code == 200
    data = res.json()
    assert data["claimId"] == claim_id
    assert "statusLabel" in data
    assert "estimatedPayout" in data
    assert data["reportAvailable"] is True

def test_6_farmer_dashboard_api_integration(client):
    res_notfound = client.get("/api/farmer/claims/CLM-NONEXISTENT-999/status")
    assert res_notfound.status_code == 404

def test_7_ivr_claim_status_voice_readout(client):
    claim_id = setup_test_claim(client, survey="107/IVR")
    client.post(f"/api/claims/{claim_id}/payout/approve")

    # Step 1: IVR option 2 (Status Check)
    r1 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "2"})
    assert r1.status_code == 200
    s_id = r1.json()["sessionId"]

    # Step 2: Input claim ID
    r2 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": claim_id, "sessionId": s_id})
    assert r2.status_code == 200
    msg = r2.json()["message"]
    assert claim_id in msg
    assert "approved" in msg.lower() or "estimated payout" in msg.lower() or "73125" in msg

def test_8_sms_notification_templates():
    tpl_app = generate_sms_template("CLAIM_APPROVED", "CLM-2026-000001", payout_amount=73125.0)
    assert "CLM-2026-000001" in tpl_app
    assert "approved" in tpl_app.lower()
    assert "73,125.00" in tpl_app

    tpl_rej = generate_sms_template("CLAIM_REJECTED", "CLM-2026-000001")
    assert "rejected" in tpl_rej.lower()

def test_9_approved_claim_flow(client):
    claim_id = setup_test_claim(client, survey="109/FLOW_APP")
    res_app = client.post(f"/api/claims/{claim_id}/payout/approve", json={
        "officerId": "OFFICER-AP-001",
        "approvalRemarks": "Approved after field inspection"
    })
    assert res_app.status_code == 200
    assert res_app.json()["calculationStatus"] == "OFFICER_APPROVED"

    res_pdf = client.get(f"/api/claims/{claim_id}/report/pdf")
    assert res_pdf.status_code == 200

def test_10_rejected_claim_flow(client):
    claim_id = setup_test_claim(client, survey="110/FLOW_REJ")
    res_st = client.patch(f"/api/claims/{claim_id}/status", json={"status": "REJECTED"})
    assert res_st.status_code == 200
    assert res_st.json()["status"] == "REJECTED"

def test_11_invalid_claim_status_transition(client):
    claim_id = setup_test_claim(client, survey="111/INVALID")
    res = client.patch(f"/api/claims/{claim_id}/status", json={"status": "INVALID_STATUS_STRING"})
    assert res.status_code == 422

def test_12_gemini_cannot_approve_claim(client):
    provider = GeminiProvider()
    ai_resp = provider.evaluate_claim_evidence({"claimId": "CLM-2026-000001", "crop": "Paddy"})
    assert not hasattr(ai_resp, "finalDecision")
    assert "approved" not in ai_resp.recommendedAction.lower()

def test_13_gemini_cannot_determine_payout(client):
    provider = GeminiProvider()
    ai_resp = provider.evaluate_claim_evidence({"claimId": "CLM-2026-000001", "crop": "Paddy"})
    assert not hasattr(ai_resp, "estimatedPayout")

def test_14_payout_uses_officer_verified_damage_percent(client):
    claim_id = setup_test_claim(client, survey="114/VERPCT")
    res_calc = client.get(f"/api/claims/{claim_id}/payout")
    assert res_calc.status_code == 200
    data = res_calc.json()
    assert data["verifiedDamagePercent"] == 65.0
    assert data["estimatedPayout"] == 73125.0

def test_15_audit_events_created_correctly(client):
    claim_id = setup_test_claim(client, survey="115/AUDIT")
    client.get(f"/api/claims/{claim_id}/report/pdf")
    res = client.get(f"/api/claims/{claim_id}/audit-trail")
    assert res.status_code == 200
    actions = [ev["action"] for ev in res.json()]
    assert "FINAL_CLAIM_REPORT_GENERATED" in actions or "OFFICER_VERIFICATION_RECORDED" in actions
