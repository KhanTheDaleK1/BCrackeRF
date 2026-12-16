#!/usr/bin/env bash
set -euo pipefail

# BCrackRF Installation Script
echo "Installing BCrackRF dependencies..."

# Install basic dependencies (assuming Kali Linux)
sudo apt update && sudo apt install -y python3-pip python3-venv

# Set up Python Virtual Environment
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt

echo "BCrackRF installed successfully."
