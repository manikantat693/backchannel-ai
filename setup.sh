#!/usr/bin/env bash
# Backchannel AI - Local setup (Mac / Linux)
set -e

echo "Backchannel AI - local setup"
echo "============================"
echo ""

python3 --version || { echo "Install Python 3.9+"; exit 1; }

python3 -m venv venv
# shellcheck disable=SC1091
source venv/bin/activate

pip install --upgrade pip -q
pip install -r requirements.txt

[ -f .env ] || cp .env.example .env

chmod +x run_live.sh start.sh list_devices.sh 2>/dev/null || true

echo ""
echo "Setup complete."
echo ""
echo "macOS: brew install blackhole-2ch"
echo "Then:  ./run_live.sh"
echo ""
