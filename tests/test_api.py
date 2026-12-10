from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def test_health_does_not_expose_secrets():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert "providers" in body
    assert "GOOGLE_API_KEY" not in response.text

def test_models_lists_supported_providers():
    response = client.get("/api/models")
    assert response.status_code == 200
    ids = {item["id"] for item in response.json()["providers"]}
    assert {"gemini", "openrouter"} <= ids

def test_chat_rejects_unknown_provider():
    response = client.post("/api/chat", json={"message": "Olá", "provider": "unknown"})
    assert response.status_code == 422
