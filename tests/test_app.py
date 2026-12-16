import pytest
from app import app

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client

def test_index(client):
    rv = client.get("/")
    assert rv.status_code == 200
    assert b"BCrackRF API is running." in rv.data

def test_healthz(client):
    rv = client.get("/healthz")
    assert rv.status_code == 200
    assert rv.json == {"status": "ok"}

def test_api_status(client):
    rv = client.get("/api/status")
    assert rv.status_code == 200
    assert "status" in rv.json
    assert rv.json["status"] == "running"

def test_404(client):
    rv = client.get("/nonexistent")
    assert rv.status_code == 404
    assert rv.json == {"error": "Not Found"}
