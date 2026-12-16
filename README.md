# BCrackRF: Raspberry Pi Wireless Diagnostic Toolkit

### An open-source, customizable, and touch-friendly wireless diagnostic tool built on a Raspberry Pi 4.

BCrackRF is a versatile toolkit designed for both industrial and hobbyist applications. It transforms a Raspberry Pi into a powerful instrument for RF spectrum analysis, Wi-Fi troubleshooting, and network diagnostics, serving as an open-source alternative to commercial products like the NetAlly AirCheck G3.

## 📊 Implementation Status

> **Status: MVP Flask skeleton implemented.** This repository currently contains a minimal Flask application skeleton (`app.py`, `requirements.txt`, `bcrackrf.service`, `install.sh`) providing the core endpoints (`/`, `/healthz`, `/api/status`). The full OpenWebRX/Docker integration and frontend UI are still pending — see the Roadmap below.

What **is** in this repo today:

* `README.md` — project vision, hardware bill of materials, planned tech stack, and setup/runbook
* `CODEX.md` / `GEMINI.md` — contributor/agent orientation docs
* `CONTRIBUTING.md`, `LICENSE` (MIT)
* `app.py` — MVP Flask skeleton with env-configurable host/port, JSON 404/405 handling, and security headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Cache-Control: no-store`)
* `requirements.txt` — pinned Flask, Werkzeug, and gunicorn dependencies
* `bcrackrf.service` — systemd unit file running the app under gunicorn (production WSGI server)
* `install.sh` — idempotent installation script (skeleton)

**Endpoints (MVP):**

| Method | Path | Description | Response |
| ------ | ---- | ----------- | -------- |
| GET | `/` | Plain-text liveness note | `BCrackRF API is running.` |
| GET | `/healthz` | Health check | `{"status": "ok"}` (200) |
| GET | `/api/status` | App status/version | `{"status": "running", "version": "0.1.0"}` (200) |
| any | other | Unknown route | `{"error": "Not Found"}` (404, JSON) |
| wrong method | e.g. POST `/healthz` | Method not allowed on known route | `{"error": "Method Not Allowed"}` (405, JSON) |

All responses include security headers: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`, and `Cache-Control: no-store`.

**Configuration:** `BCRACKRF_HOST` (default `0.0.0.0`) and `BCRACKRF_PORT` (default `5000`) env vars control bind address/port.

**Quick local run:**
```bash
python3 -m pip install -r requirements.txt
python3 app.py   # Flask dev server — local development only (binds 0.0.0.0:5000 unless env vars override)
curl localhost:5000/healthz
```

**Production run (gunicorn):** The systemd unit (`bcrackrf.service`) runs the app under [gunicorn](https://gunicorn.org/) instead of the Flask development server:

```bash
gunicorn --bind 0.0.0.0:5000 --workers 2 app:app
```

`install.sh` creates/uses `venv/`, upgrades pip, and installs `requirements.txt` (which now includes the pinned `gunicorn==23.0.0`, compatible with Flask 3.1.0/Werkzeug 3.1.9 and Python 3.9+ including the Python 3.12 used in CI and on the Pi). Override bind/port for gunicorn via `BCRACKRF_HOST`/`BCRACKRF_PORT` in the systemd unit environment.

## 🧠 Project Objective

The primary goal of BCrackRF is to create a portable and extensible platform for wireless analysis. It is built to be equally effective in rugged industrial environments (like troubleshooting Wi-Fi connectivity in a factory or cast house) and for personal RF hobbyist use (such as spectrum monitoring, wardriving, and general wireless testing). The system is designed around a touch-friendly web interface that automates complex backend processes, making powerful tools accessible at the tap of a button.

## ✨ Features

  * **Multi-Mode Operation:** Seamlessly switch between different diagnostic modes.
  * **SDR Spectrum Analysis:** Utilize a NooElec NESDR to monitor and analyze a wide range of radio frequencies with OpenWebRX.
  * **Advanced Wi-Fi Analysis (2.4/5/6 GHz):** Use a Wi-Fi 6E adapter to perform passive scans, visualize SSID/channel layouts, track signal strength (RSSI), and capture packets for deep analysis with `airodump-ng`.
  * **Touchscreen UI:** A retro-themed, web-based dashboard designed for the Raspberry Pi Touch Display, providing clear status information and simple controls.
  * **Remote Accessibility:** The dashboard and underlying services can be accessed remotely over the network.
  * **Hotspot Mode (Future):** Planned functionality to turn the device into a wireless access point for easy file transfers and remote configuration.

## 🛠️ Hardware

The BCrackRF unit is built from off-the-shelf components, housed in a custom 3D-printed enclosure.

| Component                 | Description                                                  |
| ------------------------- | ------------------------------------------------------------ |
| **Raspberry Pi 4B** | Main platform, runs all software and manages peripherals.    |
| **NooElec NESDR Nano 3** | SDR dongle for general-purpose RF analysis (VHF/UHF).        |
| **ALFA AWUS036AXML** | Primary Wi-Fi 6E USB adapter for 2.4/5/6 GHz scanning.       |
| **TP-Link TL-WN725N** | Secondary Wi-Fi adapter, reserved for Hotspot Mode.          |
| **Raspberry Pi Touch Display** | 7" touchscreen for the primary kiosk-style UI.               |
| **Custom 3D-Printed Case** | Houses all components in a compact, portable form factor.    |

## ⚙️ Software & Tech Stack

The system is built on a foundation of powerful open-source tools, orchestrated by a custom web application.

  * **Operating System:** **Kali Linux (64-bit)** for Raspberry Pi, chosen for its extensive pre-installed suite of networking and security tools.
  * **Backend:** **Python 3** with the **Flask** web framework. The backend server handles:
      * Serving the main HTML/CSS/JS dashboard.
      * Executing shell scripts to control hardware and software modes.
      * Providing API endpoints for real-time status updates (ping, time, device status).
      * Parsing `airodump-ng` output to populate Wi-Fi data tables.
  * **Frontend:** **HTML5**, **CSS3**, and vanilla **JavaScript**.
      * Retro terminal aesthetic with a focus on large, touch-friendly buttons.
      * Asynchronously fetches data from the Flask backend to update the UI without page reloads.
  * **Core Tools:**
      * **`aircrack-ng` suite:** `airodump-ng` for Wi-Fi scanning and `airmon-ng` for interface mode management.
      * **OpenWebRX:** A web-based SDR receiver, running in a **Docker** container for easy management and isolation.
      * **`uhubctl`:** For controlling USB port power to programmatically enable/disable peripherals.
  * **Automation:**
      * **`systemd`:** Used to launch the Flask application and a kiosk-mode web browser on boot.

## 🚀 Installation & Setup

> **Note:** Steps 5–8 below assume the application sources (`requirements.txt`, `bcrackrf.service`, templates) are present. The backend skeleton is now implemented; the frontend templates and OpenWebRX/Docker integration remain pending — see [Implementation Status](#-implementation-status). Until then, steps 1–4 prepare the Pi and OpenWebRX container, and the rest is the target runbook once the code lands.

1.  **Flash OS:** Flash the 64-bit Kali Linux for Raspberry Pi image to a microSD card.
2.  **Initial Configuration:**
      * Configure `/boot/firmware/config.txt` for the display and performance settings.
      * Set up your initial network connection in `/etc/netplan/` to connect to a Wi-Fi network for package installation.
3.  **Install Dependencies:**
    ```bash
    sudo apt update && sudo apt upgrade -y
    sudo apt install -y git python3-pip python3-venv aircrack-ng docker.io uhubctl chromium-browser
    ```
4.  **Set up Docker:**
    ```bash
    sudo systemctl enable --now docker
    sudo usermod -aG docker $USER
    # Log out and log back in for group changes to take effect
    # Pull the OpenWebRX container
    docker pull jketterl/openwebrx:latest
    ```
5.  **Clone the Repository:**
    ```bash
    git clone https://github.com/KhanTheDaleK1/BCrackeRF.git
    cd BCrackeRF
    ```
6.  **Set up Python Environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```
7.  **Systemd Service:** Create a `systemd` service file to auto-start the Flask application on boot via gunicorn (`ExecStart=.../venv/bin/gunicorn ... app:app`, never the Flask dev server in production). (A sample `bcrackrf.service` file is included in the repository; copy it to `/etc/systemd/system/` and enable it).
8.  **Kiosk Mode:** Configure Kali to auto-launch Chromium in kiosk mode, pointing to the local Flask server.

## 🕹️ Usage

Once the setup is complete, the Raspberry Pi will boot directly into the BCrackRF dashboard on the touchscreen.

1.  **SDR Mode:**

      * Tap the **[ Enable SDR (Start OpenWebRX) ]** button.
      * This stops the Wi-Fi analyzer if it's running, ensures the SDR dongle is powered, and starts the OpenWebRX Docker container.
      * Tap the **[ OpenWebRX ]** link to open the SDR interface and begin spectrum analysis.

2.  **Wi-Fi Analyzer Mode:**

      * Tap the **[ Activate Wi-Fi Analyzer Mode ]** button.
      * This stops the OpenWebRX container to release the SDR, puts the Wi-Fi 6E adapter into monitor mode, and starts an `airodump-ng` scan in the background.
      * The **Access Points Detected** and **Client Devices Detected** tables will begin to populate with live data from the scan.
      * Tap **[ Stop Wi-Fi Analyzer ]** to terminate the scan and return the Wi-Fi adapter to its standard managed mode.

## 🗺️ Project Roadmap

  * [x] **MVP Flask Skeleton:** Minimal Flask app with `/`, `/healthz`, `/api/status`, JSON 404/405, env-configurable host/port, security headers.
  * [x] **Production Server:** `gunicorn==23.0.0` pinned in `requirements.txt`; `bcrackrf.service` runs `gunicorn app:app` (not the Flask dev server).
  * [ ] **OpenWebRX / Docker Integration:** Backend controls for the OpenWebRX container (start/stop, enable SDR).
  * [ ] **Frontend UI:** Retro-themed, touch-friendly HTML/CSS/JS dashboard served by Flask.
  * [ ] **Hotspot Mode Implementation:** Develop the backend logic and UI controls to configure the secondary Wi-Fi adapter as an access point for file transfers.
  * [x] **Modular Install Scripts (Skeleton):** Created `install.sh` (idempotent, `set -euo pipefail`) — full Pi provisioning pending.
  * [ ] **Configuration Auditing:** Review all configuration files for security hardening and reliability.
  * [ ] **Performance Logging:** Implement logging for SDR and Wi-Fi adapter performance under various conditions to identify potential bottlenecks.
  * [ ] **UI Enhancements:** Continue to refine the user interface for clarity and usability based on real-world use.
