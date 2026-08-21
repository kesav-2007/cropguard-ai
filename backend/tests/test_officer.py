def test_officer_dashboard_endpoints(client):
    # Register farmer & claim
    f_res = client.post("/api/farmers", json={
        "name": "Officer Test Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    })
    farmer_id = f_res.json()["farmerId"]

    c_res = client.post("/api/claims", json={
        "farmerId": farmer_id,
        "surveyNumber": "100/1",
        "crop": "Paddy",
        "cultivatedAreaAcres": 4.0,
        "damageType": "Flood",
        "damageDate": "2026-08-10"
    })
    claim_id = c_res.json()["claimId"]

    # Test Officer stats endpoint
    stats_res = client.get("/api/officer/stats")
    assert stats_res.status_code == 200
    stats = stats_res.json()
    assert stats["total"] >= 1
    assert stats["REGISTERED"] >= 1

    # Test Officer claims list with filter
    claims_res = client.get("/api/officer/claims?status=REGISTERED&crop=Paddy")
    assert claims_res.status_code == 200
    claims = claims_res.json()
    assert len(claims) >= 1

    # Test Officer update claim status
    update_res = client.patch(f"/api/claims/{claim_id}/status", json={"status": "UNDER_REVIEW"})
    assert update_res.status_code == 200
    updated_claim = update_res.json()
    assert updated_claim["status"] == "UNDER_REVIEW"

    # Verify updated status
    get_claim = client.get(f"/api/claims/{claim_id}")
    assert get_claim.json()["status"] == "UNDER_REVIEW"
