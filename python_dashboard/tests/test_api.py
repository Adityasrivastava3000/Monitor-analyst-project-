from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_system_api_returns_dict():
    response = client.get("/api/system")
    assert response.status_code == 200
    assert isinstance(response.json(), dict)

def test_history_api_returns_list():
    response = client.get("/api/history")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
