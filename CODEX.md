# Codex Documentation: BCrackeRF

This document provides technical details about the `BCrackeRF` project for developers.

## Project Structure

The project is structured as follows:

*   `.git/`: Git version control files.
*   `.github/workflows/ci.yml`: CI workflow.
*   `README.md` / `CODEX.md` / `GEMINI.md` / `CONTRIBUTING.md`: Project documentation.
*   `LICENSE`: MIT license.
*   `app.py`: MVP Flask application (endpoints: `/`, `/healthz`, `/api/status`; JSON 404/405; `after_request` security headers: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, `Cache-Control: no-store`).
*   `requirements.txt`: Pinned dependencies (`Flask==3.1.0`, `Werkzeug==3.1.9`, `gunicorn==23.0.0` — production WSGI server, compatible with Flask 3.1.0/Werkzeug 3.1.9 and Python 3.9+/3.12).
*   `requirements-dev.txt`: Dev/test dependencies (`pytest`, `pyyaml`).
*   `tests/test_app.py`: Flask `test_client` tests for all endpoints, JSON 404/405, security headers, gunicorn pin, and systemd unit.
*   `tests/test_docs.py`: Documentation honesty / repo hygiene tests.
*   `bcrackrf.service`: Sample systemd unit running the app via `gunicorn app:app` (never the Flask dev server in production).
*   `install.sh`: Idempotent installer (`set -euo pipefail`, executable): apt-installs `python3-pip`/`python3-venv`, `cd`s to the script dir, creates `venv/` if missing, activates it, then `python3 -m pip install --upgrade pip` + `install -r requirements.txt`. It does not install the systemd unit.

> **Implementation status:** MVP Flask skeleton is implemented. OpenWebRX/Docker integration and the frontend UI are still pending — see the Implementation Status and Roadmap sections in `README.md`.

## Key Files

*   `README.md`: The main documentation file. Contains information about the project's objective, features, hardware, software, installation, usage, and roadmap.
*   `GEMINI.md`: A guide for interacting with the project using Gemini.
*   `app.py`: Flask app entry point; host/port configurable via `BCRACKRF_HOST` / `BCRACKRF_PORT` env vars.
*   `bcrackrf.service`: systemd unit (sample; adjust paths/user for the target Pi). Runs `gunicorn --bind ${BCRACKRF_HOST:-0.0.0.0}:${BCRACKRF_PORT:-5000} --workers 2 app:app` — the Flask dev server (`python app.py`) is for local development only.

## Development Setup

The development setup uses whatever `python3` is available locally (Flask 3.1.0/Werkzeug 3.1.9 need Python >=3.9; gunicorn 23.0.0 supports >=3.7). CI (`.github/workflows/ci.yml`) pins Python 3.12, which is also the recommended local version. The production target is a Raspberry Pi 4 with Kali Linux and the hardware specified in the `README.md`. `BCRACKRF_PORT` is validated at startup by `_parse_port` in `app.py`: non-integer or out-of-range (1-65535) values exit immediately with a friendly `SystemExit` message.

```bash
python3 -m venv venv && source venv/bin/activate
python3 -m pip install -r requirements.txt -r requirements-dev.txt
python3 -m pytest tests/ -v
python3 app.py  # Flask dev server (local only); binds BCRACKRF_HOST:BCRACKRF_PORT (default 0.0.0.0:5000)
# Production: venv/bin/gunicorn --bind ${BCRACKRF_HOST:-0.0.0.0}:${BCRACKRF_PORT:-5000} --workers 2 app:app  (exactly the bcrackrf.service ExecStart, via the install.sh venv)
```

OpenWebRX/Docker controls and the HTML/CSS/JS frontend are not yet implemented. CI (`.github/workflows/ci.yml`) runs the same pytest suite on Python 3.12 for pushes to `main` and pull requests.

*This document is intended for developers and contributors.*
