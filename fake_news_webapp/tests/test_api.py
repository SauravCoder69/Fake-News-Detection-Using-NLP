from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_predict_empty_input():
    response = client.post("/api/predict", json={"headline": "", "text": "", "url": ""})
    assert response.status_code == 422

def test_predict_realistic_text():
    response = client.post("/api/predict", json={
        "headline": "Officials announce approved budget",
        "text": "Government officials said the senate approved the budget after a public vote.",
    })
    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] in {"REAL", "FAKE"}
    assert isinstance(body["raw_label"], int)
