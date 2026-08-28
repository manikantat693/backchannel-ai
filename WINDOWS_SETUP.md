# Windows setup (VB-Cable) — do this on your laptop

## One-time (5 minutes)

### 1. Get the code
```bat
git clone https://github.com/manikantat693/backchannel-ai.git
cd backchannel-ai
git checkout cursor/backchannel-ai-implementation-dacd
```

### 2. Run setup
Double-click **`setup.bat`** or in Command Prompt:
```bat
setup.bat
```

### 3. Route audio (from your screenshots)

| Setting | Value |
|---------|--------|
| **Output** (playback) | `Speakers (2- VB-Audio Virtual Cable)` or `CABLE In 16 Ch` |
| **Input** (recording) | `CABLE Output (2- VB-Audio Virtual Cable)` ✅ you already have this |

**Important:** If Output stays on **Realtek Speakers**, Backchannel hears nothing.

**Optional — hear audio while testing:**  
Input → CABLE Output → **Device properties** → **Listen** → enable → playback device = Realtek Speakers.

## Every time you use it

Double-click **`run_live.bat`** or:
```bat
run_live.bat
```

It will:
1. Print devices (`list_devices` step)
2. Start `python backend\main.py`
3. Open **http://localhost:8000**

## Quick test

1. Set Windows **Output** to VB-Cable
2. Run `run_live.bat`
3. Play a YouTube video with clear speech
4. Watch **live transcript** cards on the web page

## Optional: Claude answers

Edit `.env`:
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```
Transcription works **without** an API key.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| No CABLE Output in device list | Reinstall VB-Cable; reboot |
| Red banner "device not found" | Run `list_devices.bat`; set `AUDIO_DEVICE_NAME` to match exact substring |
| No transcripts | Output must be VB-Cable, not Realtek |
| `python` not found | Reinstall Python with "Add to PATH" |

## Files

- `setup.bat` — install deps once
- `run_live.bat` — list devices + start LIVE server
- `list_devices.bat` — device list only
- `start.bat` — start server only (skip device preview)
