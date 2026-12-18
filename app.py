import os
from flask import Flask, jsonify, request
from sdr_control import SDRControl

app = Flask(__name__)
sdr = SDRControl()

# Env-configurable host/port
HOST = os.environ.get("BCRACKRF_HOST", "0.0.0.0")


def _parse_port(raw: str) -> int:
    try:
        port = int(raw)
    except (TypeError, ValueError) as exc:
        raise SystemExit(
            f"BCRACKRF_PORT must be an integer in 1-65535, got {raw!r}"
        ) from exc
    if not 1 <= port <= 65535:
        raise SystemExit(
            f"BCRACKRF_PORT must be in 1-65535, got {port}"
        )
    return port


PORT = _parse_port(os.environ.get("BCRACKRF_PORT", "5000"))

@app.after_request
def set_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/", methods=["GET"])
def index():
    return "BCrackRF API is running."

@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify(status="ok"), 200

@app.route("/api/status", methods=["GET"])
def api_status():
    return jsonify(
        status="running",
        version="0.1.0"
    ), 200

@app.route("/api/sdr/power", methods=["GET", "POST"])
def sdr_power():
    if request.method == "POST":
        data = request.get_json()
        if not data or "enabled" not in data:
            return jsonify(error="Invalid request, 'enabled' (bool) required"), 400
        sdr.set_power(data["enabled"])
        return jsonify(enabled=sdr.get_power()), 200
    else:
        return jsonify(enabled=sdr.get_power()), 200

@app.errorhandler(404)
def resource_not_found(e):
    return jsonify(error="Not Found"), 404


@app.errorhandler(405)
def method_not_allowed(e):
    return jsonify(error="Method Not Allowed"), 405

if __name__ == "__main__":
    app.run(host=HOST, port=PORT)
