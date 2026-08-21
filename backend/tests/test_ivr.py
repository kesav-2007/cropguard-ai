def test_ivr_workflow_and_auto_claim(client):
    # Step 1: Register farmer first
    farmer_payload = {
        "name": "IVR Farmer",
        "phone": "9876543210",
        "district": "Eluru",
        "mandal": "Bhimadole",
        "village": "Pulla"
    }
    farmer_res = client.post("/api/farmers", json=farmer_payload)
    farmer_id = farmer_res.json()["farmerId"]

    # Step 2: Call IVR Main Menu
    ivr_res1 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": ""})
    assert ivr_res1.status_code == 200
    data1 = ivr_res1.json()
    assert data1["sessionState"] == "MAIN_MENU"

    # Step 3: Select option 1 (Register claim) -> moves to LANGUAGE_SELECTION
    ivr_res2 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data1["sessionId"]})
    assert ivr_res2.status_code == 200
    data2 = ivr_res2.json()
    assert data2["sessionState"] == "LANGUAGE_SELECTION"

    # Step 4: Select English (1) -> phone matches farmer -> auto moves to SURVEY_NUMBER
    ivr_res3 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data2["sessionId"]})
    data3 = ivr_res3.json()
    assert data3["sessionState"] == "SURVEY_NUMBER"

    # Step 5: Input Survey Number "55/2" -> moves to CROP_SELECTION
    ivr_res4 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "55/2", "sessionId": data3["sessionId"]})
    data4 = ivr_res4.json()
    assert data4["sessionState"] == "CROP_SELECTION"

    # Step 6: Select Paddy (1) -> moves to AREA
    ivr_res5 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data4["sessionId"]})
    data5 = ivr_res5.json()
    assert data5["sessionState"] == "AREA"

    # Step 7: Input Area "3.5" -> moves to DAMAGE_TYPE
    ivr_res6 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "3.5", "sessionId": data5["sessionId"]})
    data6 = ivr_res6.json()
    assert data6["sessionState"] == "DAMAGE_TYPE"

    # Step 8: Select Flood (1) -> moves to DAMAGE_DATE
    ivr_res7 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data6["sessionId"]})
    data7 = ivr_res7.json()
    assert data7["sessionState"] == "DAMAGE_DATE"

    # Step 9: Input Date "1" (Today) -> moves to CONFIRMATION
    ivr_res8 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data7["sessionId"]})
    data8 = ivr_res8.json()
    assert data8["sessionState"] == "CONFIRMATION"

    # Step 10: Confirm submission (1) -> Auto creates claim & sends SMS -> moves to COMPLETED
    ivr_res9 = client.post("/api/ivr/session", json={"phone": "9876543210", "input": "1", "sessionId": data8["sessionId"]})
    data9 = ivr_res9.json()
    assert data9["sessionState"] == "COMPLETED"
    assert "CLM-2026-" in data9["message"]

    # Verify claim exists in database
    claims_res = client.get(f"/api/farmers/{farmer_id}/claims")
    assert len(claims_res.json()) == 1
    assert claims_res.json()[0]["survey_number"] == "55/2"

    # Verify SMS was recorded
    sms_res = client.get("/api/sms/9876543210")
    assert len(sms_res.json()) >= 1
