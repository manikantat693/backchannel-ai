# Backchannel AI — LOCAL ONLY

> **Run on your laptop.** This app needs VB-Cable (Windows) or BlackHole (Mac) on your machine.  
> **Do not run `main.py` or audio capture in a cloud agent VM** — there is no system audio there.

## Windows (your setup)

```bat
setup.bat
run_live.bat
```

Then open **http://localhost:8000**

Full steps: **[WINDOWS_SETUP.md](WINDOWS_SETUP.md)**

## macOS

```bash
./setup.sh
./run_live.sh
```

## What runs locally

| Component | Where |
|-----------|--------|
| VB-Cable / BlackHole | Your OS |
| Whisper (faster-whisper) | Your CPU/GPU |
| FastAPI + web UI | `localhost:8000` |
| Claude API (optional) | Your API key in `.env` |

## Sound routing (Windows)

| | Device |
|---|--------|
| **Output** | `Speakers (2- VB-Audio Virtual Cable)` |
| **Input** | `CABLE Output (2- VB-Audio Virtual Cable)` |

## Config (`.env`)

```env
AUDIO_DEVICE_NAME=CABLE Output
ANTHROPIC_API_KEY=          # optional — transcription works without it
```

## Scripts

| Script | Purpose |
|--------|---------|
| `setup.bat` / `setup.sh` | Install Python deps (once) |
| `run_live.bat` / `run_live.sh` | List devices + start LIVE server |
| `list_devices.bat` | Print audio devices only |

## For AI / Cursor agents

See **[AGENTS.md](AGENTS.md)** — edit code here; user runs on their machine.
