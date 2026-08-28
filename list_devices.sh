#!/usr/bin/env bash
# List PortAudio devices — confirm "CABLE Output" / BlackHole under INPUT
cd "$(dirname "$0")"
if [ -f "venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  source venv/bin/activate
fi
python3 backend/audio_capture.py
