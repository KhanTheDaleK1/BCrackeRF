# Codex Documentation: BCrackeRF

This document provides technical details about the `BCrackeRF` project for developers.

## Project Structure

The project is structured as follows:

*   `.git/`: Git version control files.
*   `.github/workflows/ci.yml`: CI workflow.
*   `README.md` / `CODEX.md` / `GEMINI.md` / `CONTRIBUTING.md`: Project documentation.
*   `LICENSE`: MIT license.
*   `app.py`: MVP Flask application (endpoints: `/`, `/healthz`, `/api/status`).
*   `requirements.txt`: Pinned Flask + Werkzeug dependencies (`Flask==3.1.0`, `Werkzeug==3.1.9`).
*   `requirements-dev.txt`: Dev/test dependencies (`pytest`, `pyyaml`).
*   `tests/test_app.py`: Flask `test_client` tests for all endpoints + JSON 404.
*   `tests/test_docs.py`: Documentation honesty / repo hygiene tests.
*   `bcrackrf.service`: Sample systemd unit for the Flask app.
*   `install.sh`: Skeleton idempotent installer (`set -euo pipefail`, executable).

> **Implementation status:** MVP Flask skeleton is implemented. OpenWebRX/Docker integration and the frontend UI are still pending — see the Implementation Status and Roadmap sections in `README.md`.

## Key Files

*   `README.md`: The main documentation file. Contains information about the project's objective, features, hardware, software, installation, usage, and roadmap.
*   `GEMINI.md`: A guide for interacting with the project using Gemini.
*   `app.py`: Flask app entry point; host/port configurable via `BCRACKRF_HOST` / `BCRACKRF_PORT` env vars.
*   `bcrackrf.service`: systemd unit (sample; adjust paths/user for the target Pi).

## Development Setup

The development setup requires Python 3.12+ for local/CI testing. The production target is a Raspberry Pi 4 with Kali Linux and the hardware specified in the `README.md`.

```bash
python3 -m pip install -r requirements.txt
python3 -m pip install -r requirements-dev.txt
python3 -m pytest tests/ -v
python3 app.py  # binds BCRACKRF_HOST:BCRACKRF_PORT (default 0.0.0.0:5000)
```

OpenWebRX/Docker controls and the HTML/CSS/JS frontend are not yet implemented. CI (`.github/workflows/ci.yml`) runs the same pytest suite on Python 3.12 for pushes to `main` and pull requests.

*This document is intended for developers and contributors.*
