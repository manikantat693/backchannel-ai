# 🚀 Backchannel AI — Local quick start

Runs on **your laptop only** (not cloud).

## Windows (VB-Cable)

1. Install [VB-Cable](https://vb-audio.com/Cable/)
2. ```bat
   git clone https://github.com/manikantat693/backchannel-ai.git
   cd backchannel-ai
   setup.bat
   ```
3. **Sound:** Output → `Speakers (2- VB-Audio Virtual Cable)` · Input → `CABLE Output`
4. ```bat
   run_live.bat
   ```
5. Open **http://localhost:8000** · play YouTube to test transcripts

## macOS (BlackHole)

```bash
brew install blackhole-2ch
./setup.sh
./run_live.sh
```

## Optional: Claude answers

```env
ANTHROPIC_API_KEY=sk-ant-...
```

Transcription works without an API key.

## Phone

Same WiFi → `http://<laptop-ip>:8000` (run `ipconfig` / `ifconfig`)

More: [WINDOWS_SETUP.md](WINDOWS_SETUP.md) · [LOCAL.md](LOCAL.md)
