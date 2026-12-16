#!/usr/bin/env bash
set -euo pipefail

# BCrackRF Installation Script
# Safe to run from any cwd: operates inside the directory containing this script.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Installing BCrackRF dependencies..."

# Install basic dependencies (assuming Kali Linux / Debian)
sudo apt update && sudo apt install -y python3-pip python3-venv

# Set up Python Virtual Environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
# shellcheck source=/dev/null
source venv/bin/activate
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt

echo "BCrackRF installed successfully."
