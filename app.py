import os
from flask import Flask, jsonify

app = Flask(__name__)

# Env-configurable host/port
HOST = os.environ.get("BCRACKRF_HOST", "0.0.0.0")
PORT = int(os.environ.get("BCRACKRF_PORT", 5000))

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

@app.errorhandler(404)
def resource_not_found(e):
    return jsonify(error="Not Found"), 404

if __name__ == "__main__":
    app.run(host=HOST, port=PORT)
