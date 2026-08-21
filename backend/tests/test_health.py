def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "crop-insurance-backend"
    assert "version" in data
    assert "gemini_configured" in data

def test_gemini_health_check(client):
    response = client.get("/api/health/gemini")
    assert response.status_code == 200
    data = response.json()
    assert "Gemini configured" in data
    assert isinstance(data["Gemini configured"], bool)
    # Ensure no API key is leaked in response
    assert "key" not in data
    assert "api_key" not in data

