# 🎙️ Backchannel AI

**Local-only** real-time meeting assistant — runs on **your laptop**, listens to system audio via VB-Cable (Windows) or BlackHole (Mac), transcribes with local Whisper, and optionally answers via Claude.

> ⚠️ **Not a cloud app.** Install and run on your machine. See **[LOCAL.md](LOCAL.md)**.

## Quick start (Windows + VB-Cable)

```bat
git clone https://github.com/manikantat693/backchannel-ai.git
cd backchannel-ai
setup.bat
run_live.bat
```

Open **http://localhost:8000** · Full guide: **[WINDOWS_SETUP.md](WINDOWS_SETUP.md)**

### Sound routing (required)

| Setting | Value |
|---------|--------|
| **Output** | `Speakers (2- VB-Audio Virtual Cable)` |
| **Input** | `CABLE Output (2- VB-Audio Virtual Cable)` |

## Quick start (macOS)

```bash
brew install blackhole-2ch
./setup.sh
./run_live.sh
```

## What runs where

Everything runs **on your laptop**:

- **Audio capture** — VB-Cable / BlackHole (virtual device)
- **Transcription** — faster-whisper locally (free)
- **Web UI** — `http://localhost:8000` on your WiFi
- **Claude answers** — optional; add `ANTHROPIC_API_KEY` to `.env`

## Cost defaults

- Whisper `tiny` — local, $0
- Claude **Haiku** — cheap short answers (optional)
- See [docs/COST.md](docs/COST.md)

## Scripts

| Windows | macOS/Linux | Purpose |
|---------|-------------|---------|
| `setup.bat` | `setup.sh` | One-time install |
| `run_live.bat` | `run_live.sh` | List devices + start LIVE |
| `list_devices.bat` | `python backend/audio_capture.py` | Device check |

## Configuration (`.env`)

```env
AUDIO_DEVICE_NAME=CABLE Output
ANTHROPIC_API_KEY=          # optional
WHISPER_MODEL_SIZE=tiny
```

## Architecture

```
System audio → VB-Cable/BlackHole → Whisper (local) → Claude (optional) → Phone UI
```

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## For developers / Cursor

**Local Desktop only** — do not use Cloud Agents (saves tokens). See **[LOCAL.md](LOCAL.md)**.

| Badge on old chat | Meaning |
|-------------------|---------|
| **Cloud** | That session ran on Cursor's VM — archive it |
| **From Mobile** | Started from phone — also cloud |

Open folder locally → **Ctrl+I** → **This PC** → run `setup.bat` + `run_live.bat` yourself.

## License

MIT — see [LICENSE](LICENSE)
