# 🎙️ Backchannel AI

**Innovative, lightweight real-time meeting assistant** that listens to your meeting audio, detects questions, and delivers AI-generated answers to your phone with text-to-speech.

## 💰 Cost-optimized by default

- **Claude Haiku** (not Sonnet) for short answers
- **Local Whisper `tiny`** — free on-device STT
- **Local question filter** — skips Claude when the chunk isn’t a question
- **5‑minute dedup** — no repeat API charges
- **Demo mode** — `$0` with mock answers (no API key)

See [docs/COST.md](docs/COST.md).

### Run locally (free demo)

```bash
python3 backend/main_demo.py
# open http://localhost:8000
```

### Windows + VB-Cable (LIVE)

See **[WINDOWS_SETUP.md](WINDOWS_SETUP.md)** — run `setup.bat` once, then `run_live.bat`.

## ✨ Key Features

- **Real-time Question Detection** - Automatically identifies questions in meeting audio
- **Instant AI Answers** - Uses Claude AI to generate concise, helpful responses
- **Phone Integration** - Beautiful mobile web interface with auto-speak capability
- **Voice Activity Detection** - Pauses processing while you're speaking
- **Smart Deduplication** - Prevents answering the same question multiple times
- **Auto-Configuration** - Detects your OS and configures audio devices automatically
- **Progressive Web App** - Modern, responsive UI that works great on mobile

## 🏗️ Architecture

```
┌─────────────────┐
│  Virtual Audio  │  BlackHole (Mac) / VB-Cable (Windows)
│     Device      │  
└────────┬────────┘
         │ System Audio (meeting call audio only)
         ▼
┌─────────────────┐
│ Audio Capture   │  Captures 5-second rolling audio chunks
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Transcription  │  faster-whisper (local Whisper model)
│   (Whisper)     │
└────────┬────────┘
         │ Text transcript
         ▼
┌─────────────────┐      ┌──────────────┐
│   QA Engine     │─────▶│  Claude API  │
│                 │◀─────│              │
└────────┬────────┘      └──────────────┘
         │ Question + Answer
         ▼
┌─────────────────┐
│   WebSocket     │  Real-time push to connected devices
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Mobile Web UI  │  Auto-speak with speed control
│   (Your Phone)  │
└─────────────────┘

┌─────────────────┐
│ Local Microphone│  Used ONLY for Voice Activity Detection
└─────────────────┘  (pauses processing while you speak)
```

## 📋 Prerequisites

### 1. Virtual Audio Device

**macOS:**
```bash
brew install blackhole-2ch
```
Or download from: https://existential.audio/blackhole/

**Windows:**
Download and install VB-Cable: https://vb-audio.com/Cable/

**Linux:**
PulseAudio (usually pre-installed)

### 2. Python 3.9+

Check your version:
```bash
python3 --version
```

### 3. Claude API Key

1. Go to https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-ant-`)

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Navigate to the project directory
cd /path/to/backchannel-ai

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
# Copy example config
cp .env.example .env

# Edit .env and add your API key
nano .env  # or use your favorite editor
```

Required configuration:
```env
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

Optional (auto-detected if not specified):
```env
AUDIO_DEVICE_NAME=BlackHole 2ch  # or leave empty for auto-detection
WHISPER_MODEL_SIZE=base           # tiny, base, small, medium, large
```

### 3. Configure Audio Routing

**macOS:**
1. Open **Audio MIDI Setup** (in Applications/Utilities)
2. Click the **+** button → "Create Multi-Output Device"
3. Check both your speakers/headphones AND BlackHole 2ch
4. In your meeting app (Zoom, Teams, etc.), set audio output to this Multi-Output Device
5. In System Settings → Sound, set output to the Multi-Output Device

**Windows:**
1. Right-click the speaker icon → Sounds → Playback tab
2. Right-click CABLE Input → Set as Default Device
3. Open your meeting app and select CABLE Input as the speaker device
4. Use "Listen to this device" feature to hear audio through your regular speakers

**Linux:**
Use PulseAudio Volume Control (pavucontrol) to route meeting audio through the appropriate loopback device.

### 4. Start the Server

```bash
# From the workspace directory
python3 backend/main.py
```

You should see:
```
INFO - Starting Backchannel AI...
INFO - Audio device: BlackHole 2ch
INFO - Whisper model loaded successfully
INFO - Audio capture started
INFO - Server started on http://0.0.0.0:8000
```

### 5. Connect Your Phone

1. Make sure your phone is on the same WiFi network as your laptop
2. Find your laptop's local IP address:
   
   **macOS/Linux:**
   ```bash
   ifconfig | grep "inet "
   # Look for something like: inet 192.168.1.100
   ```
   
   **Windows:**
   ```cmd
   ipconfig
   # Look for IPv4 Address under your WiFi adapter
   ```

3. On your iPhone, open Safari and go to:
   ```
   http://192.168.1.100:8000
   ```
   (Replace with your actual IP address)

4. (Optional) Add to Home Screen for a native app-like experience:
   - Tap the Share button
   - Scroll down and tap "Add to Home Screen"

## 🎯 How to Use

1. **Join your meeting** with audio output set to the virtual device
2. **Start Backchannel AI** on your laptop
3. **Open the web page** on your phone
4. **Let it run** - the app will:
   - Listen to meeting audio continuously
   - Detect when questions are asked
   - Generate concise answers using Claude
   - Push answers to your phone in real-time
   - Automatically speak the answer (if auto-speak is ON)

### Phone Controls

- **Speech Speed** - Choose from 4 speed presets (0.7× to 1.3×)
- **Auto-Speak** - Toggle automatic text-to-speech on/off
- **Manual Speak** - Tap the "🔊 Speak" button on any answer card

## 🔧 Troubleshooting

### Audio device not found

Run this to see available devices:
```bash
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

Then update `.env` with the exact device name:
```env
AUDIO_DEVICE_NAME=Your Device Name Here
```

### No questions detected

Check the logs for transcription output:
```env
LOG_LEVEL=DEBUG
```

Restart the server and verify that audio is being transcribed correctly.

### Phone won't connect

1. Verify both devices are on the same WiFi
2. Check firewall settings (port 8000 must be open)
3. Try accessing from laptop first: http://localhost:8000

### Whisper is too slow

Try a smaller model:
```env
WHISPER_MODEL_SIZE=tiny
```

Or use GPU acceleration (requires compatible hardware):
```bash
pip install faster-whisper[gpu]
```

## 🎛️ Configuration Options

| Variable | Default | Description |
|----------|---------|-------------|
| `ANTHROPIC_API_KEY` | (required) | Your Claude API key |
| `AUDIO_DEVICE_NAME` | auto-detect | Virtual audio device name |
| `WHISPER_MODEL_SIZE` | base | Whisper model: tiny, base, small, medium, large |
| `HOST` | 0.0.0.0 | Server host |
| `PORT` | 8000 | Server port |
| `CHUNK_DURATION_SECONDS` | 5.0 | Audio chunk length for processing |
| `SAMPLE_RATE` | 16000 | Audio sample rate |
| `VAD_THRESHOLD` | 0.02 | Voice activity detection sensitivity |
| `CLAUDE_MODEL` | claude-sonnet-4-20250514 | Claude model to use |
| `MAX_ANSWER_TOKENS` | 150 | Maximum answer length |
| `LOG_LEVEL` | INFO | Logging level: DEBUG, INFO, WARNING, ERROR |

## 📁 Project Structure

```
backchannel-ai/
├── backend/
│   ├── main.py              # FastAPI app & orchestration
│   ├── config.py            # Configuration & settings
│   ├── audio_capture.py     # System audio capture
│   ├── transcribe.py        # Whisper transcription
│   ├── vad.py               # Voice activity detection
│   └── qa_engine.py         # Question detection & Claude API
├── frontend/
│   └── index.html           # Progressive web app UI
├── requirements.txt         # Python dependencies
├── .env.example             # Example configuration
└── README.md                # This file
```

## 🚀 Advanced Usage

### Run as a background service (macOS)

Create `~/Library/LaunchAgents/com.backchannel-ai.plist`:
```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.backchannel-ai</string>
    <key>ProgramArguments</key>
    <array>
        <string>/path/to/venv/bin/python</string>
        <string>/path/to/backend/main.py</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/path/to/backchannel-ai</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
</dict>
</plist>
```

Load the service:
```bash
launchctl load ~/Library/LaunchAgents/com.backchannel-ai.plist
```

### Custom system prompts

Edit `qa_engine.py` to customize how Claude analyzes questions and generates answers.

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional language support
- Better question classification
- Answer caching and learning
- Integration with more meeting platforms
- Mobile app versions

## 📝 License

MIT License - feel free to modify and use for your needs.

## 🙏 Acknowledgments

- **Anthropic** for Claude API
- **OpenAI** for Whisper
- **faster-whisper** team for the efficient implementation
- Virtual audio device creators (BlackHole, VB-Cable)

---

**Built with ❤️ for better meeting experiences**

Need help? Open an issue on GitHub or check the troubleshooting section above.
