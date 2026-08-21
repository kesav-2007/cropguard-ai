import pytest
from app.services.ai.gemini_provider import GeminiProvider

def create_test_policy(client, code="TEST-POL-001"):
    policy_payload = {
        "policyCode": code,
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
    }
    return client.post("/api/policies", json=policy_payload)

def create_test_claim(client, survey="101/A"):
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
    res = client.post("/api/claims", json=claim_payload)
    return res.json()["claimId"]

def test_1_policy_creation(client):
    res = create_test_policy(client, code="AP-PMFBY-2026-PADDY-TEST")
    assert res.status_code == 201
    data = res.json()
    assert data["policyCode"] == "AP-PMFBY-2026-PADDY-TEST"
    assert data["sumInsuredPerAcre"] == 25000.0

def test_2_policy_retrieval(client):
    create_test_policy(client, code="POL-LIST-TEST")
    response = client.get("/api/policies")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_3_payout_calculation_without_verification_rejection(client):
    claim_id = create_test_claim(client, survey="102/B")
    create_test_policy(client, code="POL-CALC-NOVER")
    res_calc = client.post(f"/api/claims/{claim_id}/payout/calculate")
    assert res_calc.status_code == 400
    assert "verification is required" in res_calc.json()["detail"].lower()

def test_4_negative_affected_area_rejection(client):
    claim_id = create_test_claim(client, survey="103/C")
    ver_payload = {
        "verifiedAffectedAreaAcres": -1.5,
        "verifiedDamagePercent": 50.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD"
    }
    res = client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)
    assert res.status_code in [400, 422]

def test_5_affected_area_greater_than_insured_area_rejection(client):
    claim_id = create_test_claim(client, survey="104/D") # Insured area is 4.5 acres
    ver_payload = {
        "verifiedAffectedAreaAcres": 10.0,
        "verifiedDamagePercent": 50.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD"
    }
    res = client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)
    assert res.status_code in [400, 422]

def test_6_damage_percentage_below_0_rejection(client):
    claim_id = create_test_claim(client, survey="105/E")
    ver_payload = {
        "verifiedAffectedAreaAcres": 2.0,
        "verifiedDamagePercent": -5.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD"
    }
    res = client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)
    assert res.status_code in [400, 422]

def test_7_damage_percentage_above_100_rejection(client):
    claim_id = create_test_claim(client, survey="106/F")
    ver_payload = {
        "verifiedAffectedAreaAcres": 2.0,
        "verifiedDamagePercent": 150.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD"
    }
    res = client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)
    assert res.status_code in [400, 422]

def test_8_successful_officer_verification(client):
    claim_id = create_test_claim(client, survey="107/G")
    ver_payload = {
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD",
        "remarks": "Verified ground flood damage."
    }
    res = client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)
    assert res.status_code == 200
    data = res.json()
    assert data["claimId"] == claim_id
    assert data["verifiedAffectedAreaAcres"] == 3.2
    assert data["verifiedDamagePercent"] == 65.0

def test_9_successful_payout_calculation(client):
    claim_id = create_test_claim(client, survey="108/H")
    create_test_policy(client, code="POL-CALC-SUCCESS")
    ver_payload = {
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0,
        "verificationMethod": "SATELLITE_DRONE_FIELD"
    }
    client.post(f"/api/claims/{claim_id}/verification", json=ver_payload)

    # Insured area: 4.5 acres, Rate: 25,000 => Insured amount: 112,500
    # Verified damage: 65% => Loss & Payout: 73,125
    res = client.post(f"/api/claims/{claim_id}/payout/calculate")
    assert res.status_code == 200
    data = res.json()
    assert data["claimId"] == claim_id
    assert data["insuredAreaAcres"] == 4.5
    assert data["verifiedAffectedAreaAcres"] == 3.2
    assert data["verifiedDamagePercent"] == 65.0
    assert data["insuredAmount"] == 112500.0
    assert data["estimatedEligibleLoss"] == 73125.0
    assert data["estimatedPayout"] == 73125.0
    assert data["calculationStatus"] == "PENDING_OFFICER_APPROVAL"

def test_10_successful_officer_approval(client):
    claim_id = create_test_claim(client, survey="109/I")
    create_test_policy(client, code="POL-APPROVE-SUCCESS")
    client.post(f"/api/claims/{claim_id}/verification", json={
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0
    })
    client.post(f"/api/claims/{claim_id}/payout/calculate")

    res = client.post(f"/api/claims/{claim_id}/payout/approve", json={
        "officerId": "OFFICER-AP-001",
        "approvalRemarks": "Approved after review"
    })
    assert res.status_code == 200
    data = res.json()
    assert data["calculationStatus"] == "OFFICER_APPROVED"
    assert data["approvedBy"] == "OFFICER-AP-001"

    # Verify claim status updated to APPROVED
    res_claim = client.get(f"/api/claims/{claim_id}")
    assert res_claim.status_code == 200
    assert res_claim.json()["status"] == "APPROVED"

def test_11_gemini_cannot_approve_payout_or_modify_payout(client):
    provider = GeminiProvider()
    evidence_payload = {
        "claimId": "CLM-2026-000001",
        "crop": "Paddy",
        "damageType": "Flood",
        "sentinel2": {"ndviChangePercent": -56.9},
        "sentinel1": {"waterAffectedAreaPercent": 60.0}
    }
    ai_resp = provider.evaluate_claim_evidence(evidence_payload)
    
    assert not hasattr(ai_resp, "estimatedPayout")
    assert not hasattr(ai_resp, "payoutStatus")
    assert "approved" not in ai_resp.recommendedAction.lower()

def test_12_audit_event_creation(client):
    claim_id = create_test_claim(client, survey="110/J")
    client.post(f"/api/claims/{claim_id}/verification", json={
        "verifiedAffectedAreaAcres": 3.2,
        "verifiedDamagePercent": 65.0
    })

    res = client.get(f"/api/claims/{claim_id}/audit-trail")
    assert res.status_code == 200
    events = res.json()
    assert isinstance(events, list)
    assert len(events) >= 1
    actions = [ev["action"] for ev in events]
    assert "OFFICER_VERIFICATION_RECORDED" in actions
