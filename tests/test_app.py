import pytest
import subprocess
import sys
from app import app, _parse_port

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

def test_405_json_response(client):
    rv = client.post("/healthz")
    assert rv.status_code == 405
    assert rv.content_type == "application/json"
    assert "error" in rv.json

def test_404(client):
    rv = client.get("/nonexistent")
    assert rv.status_code == 404
    assert rv.content_type == "application/json"
    assert rv.json == {"error": "Not Found"}

def test_parse_port_accepts_valid_ports():
    assert _parse_port("5000") == 5000
    assert _parse_port("1") == 1
    assert _parse_port("65535") == 65535

@pytest.mark.parametrize("raw", ["abc", "", "0", "65536", "-1", "99999"])
def test_parse_port_rejects_invalid_ports(raw):
    with pytest.raises(SystemExit):
        _parse_port(raw)

def test_bad_port_env_exits_cleanly():
    # End-to-end: invalid BCRACKRF_PORT must fail with the friendly
    # SystemExit message, not a raw ValueError traceback.
    result = subprocess.run(
        [sys.executable, "-c", "import app"],
        capture_output=True, text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "BCRACKRF_PORT": "abc"},
    )
    assert result.returncode != 0
    assert "BCRACKRF_PORT must be an integer" in (result.stderr + result.stdout)
    assert "ValueError" not in (result.stderr + result.stdout)
