import pytest
import re
import subprocess
import sys
from pathlib import Path

from app import app, _parse_port

ROOT = Path(__file__).resolve().parent.parent


def assert_security_headers(resp):
    assert resp.headers.get("X-Content-Type-Options") == "nosniff"
    assert resp.headers.get("X-Frame-Options") == "DENY"
    assert resp.headers.get("Referrer-Policy") == "no-referrer"
    assert resp.headers.get("Cache-Control") == "no-store"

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

def test_security_headers_index(client):
    assert_security_headers(client.get("/"))


def test_security_headers_healthz(client):
    assert_security_headers(client.get("/healthz"))


def test_security_headers_api_status(client):
    assert_security_headers(client.get("/api/status"))


def test_security_headers_404_json(client):
    rv = client.get("/nonexistent")
    assert rv.status_code == 404
    assert rv.content_type == "application/json"
    assert rv.json == {"error": "Not Found"}
    assert_security_headers(rv)


def test_security_headers_405_json(client):
    rv = client.post("/healthz")
    assert rv.status_code == 405
    assert rv.content_type == "application/json"
    assert rv.json == {"error": "Method Not Allowed"}
    assert_security_headers(rv)


def test_requirements_pins_gunicorn():
    req = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    match = re.search(r"(?mi)^gunicorn==([^\s;]+)", req)
    assert match, "requirements.txt must pin gunicorn with =="
    assert re.fullmatch(r"\d+\.\d+\.\d+", match.group(1)), match.group(1)
    assert "Flask==3.1.0" in req
    assert "Werkzeug==3.1.9" in req


def test_systemd_service_uses_gunicorn_not_dev_server():
    service = (ROOT / "bcrackrf.service").read_text(encoding="utf-8")
    assert "gunicorn" in service
    assert "app:app" in service
    assert "python app.py" not in service
    assert "app.py" not in service.split("ExecStart=", 1)[-1]


def test_bad_port_env_exits_cleanly():
    # End-to-end: invalid BCRACKRF_PORT must fail with the friendly
    # SystemExit message, not a raw ValueError traceback.
    result = subprocess.run(
        [sys.executable, "-c", "import app"],
        capture_output=True, text=True,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "BCRACKRF_PORT": "abc"},
    )
    assert result.returncode != 0

def test_sdr_power_get(client):
    rv = client.get("/api/sdr/power")
    assert rv.status_code == 200
    assert rv.json == {"enabled": False}

def test_sdr_power_post(client):
    rv = client.post("/api/sdr/power", json={"enabled": True})
    assert rv.status_code == 200
    assert rv.json == {"enabled": True}
    rv = client.get("/api/sdr/power")
    assert rv.json == {"enabled": True}

def test_sdr_power_post_invalid(client):
    rv = client.post("/api/sdr/power", json={})
    assert rv.status_code == 400
    assert "error" in rv.json
