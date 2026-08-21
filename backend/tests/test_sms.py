def test_sms_simulation(client):
    payload = {
        "phone": "9876543210",
        "message": "Your claim CLM-2026-000001 has been registered."
    }
    send_res = client.post("/api/sms/send", json=payload)
    assert send_res.status_code == 200
    data = send_res.json()
    assert data["success"] is True
    assert data["status"] == "SIMULATED"

    # Get SMS history for phone
    get_res = client.get("/api/sms/9876543210")
    assert get_res.status_code == 200
    messages = get_res.json()
    assert len(messages) >= 1
    assert messages[0]["message"] == "Your claim CLM-2026-000001 has been registered."
