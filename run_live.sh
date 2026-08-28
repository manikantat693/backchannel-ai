#!/usr/bin/env bash
# Backchannel AI — LIVE on your Mac/Linux machine (not cloud)
set -e
cd "$(dirname "$0")"

echo ""
echo "============================================================"
echo "  Backchannel AI - LIVE (local system audio)"
echo "============================================================"
echo ""

if [ ! -f "venv/bin/activate" ]; then
  echo "venv not found — running setup.sh first..."
  ./setup.sh
fi

# shellcheck disable=SC1091
source venv/bin/activate

[ -f .env ] || cp .env.example .env

echo ""
echo "--- Audio devices (look for BlackHole / pulse under INPUT) ---"
python3 backend/audio_capture.py
echo ""
read -r -p "Press Enter to start LIVE server (Ctrl+C to cancel)..."

echo ""
echo "Open: http://localhost:8000"
echo "Phone (same WiFi): http://$(hostname -I 2>/dev/null | awk '{print $1}'):8000"
echo ""

cd backend && python3 main.py
