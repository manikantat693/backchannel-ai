# 🚀 Backchannel AI - Quick Start Guide

Get up and running in **5 minutes**!

## Prerequisites

- **Python 3.9+** installed
- **Anthropic API key** (get free credits at [console.anthropic.com](https://console.anthropic.com))
- **Virtual audio device** (we'll set this up)

## Step 1: Install Virtual Audio Device (5 minutes)

### macOS
```bash
brew install blackhole-2ch
```
*No homebrew?* Download from: https://existential.audio/blackhole/

### Windows
Download and install **VB-Cable**: https://vb-audio.com/Cable/

### Linux
Usually pre-installed with PulseAudio. No action needed!

## Step 2: Setup Backchannel AI (2 minutes)

```bash
# Clone the repository
git clone https://github.com/manikantat693/backchannel-ai
cd backchannel-ai

# Run the setup script
./setup.sh  # macOS/Linux
# or
setup.bat   # Windows
```

## Step 3: Configure (1 minute)

Edit the `.env` file and add your API key:
```bash
nano .env  # or use any text editor
```

Required setting:
```env
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

Save and close!

## Step 4: Route Audio (3 minutes)

### macOS

1. Open **Audio MIDI Setup** (Spotlight: `cmd+space`, type "Audio MIDI")
2. Click **+** button → "Create Multi-Output Device"
3. Check BOTH:
   - ✅ Your speakers/headphones
   - ✅ BlackHole 2ch
4. In your meeting app (Zoom, Teams, etc.), set audio output to **Multi-Output Device**

### Windows

1. Right-click the **speaker icon** → Sounds → Playback tab
2. Right-click **CABLE Input** → Set as Default Device
3. Right-click your regular speakers → Properties → Listen tab
4. Check "Listen to this device" → Apply
5. In your meeting app, select **CABLE Input** as speaker

## Step 5: Start the Server (30 seconds)

```bash
./start.sh  # macOS/Linux
# or
start.bat   # Windows
```

You'll see:
```
✅ Configuration looks good!
📱 Connect your phone to: http://192.168.1.100:8000
Starting server...
```

## Step 6: Connect Your Phone (30 seconds)

1. **Make sure your phone is on the same WiFi** as your laptop
2. **Open Safari** (or any browser) on your phone
3. **Go to the URL** shown in the terminal (e.g., `http://192.168.1.100:8000`)
4. **Bookmark or add to home screen** for easy access

## Step 7: Test It! (1 minute)

1. **Join a test meeting** or play a video with someone asking questions
2. **Watch your phone** - it should show questions and answers
3. **Adjust speech speed** using the controls if needed
4. **Toggle auto-speak** on/off as you prefer

## 🎉 You're Done!

The system is now:
- ✅ Listening to your meeting audio
- ✅ Transcribing in real-time
- ✅ Detecting questions
- ✅ Generating AI answers
- ✅ Pushing to your phone
- ✅ Speaking answers aloud

## 🎯 Daily Use

### Before Each Meeting

1. **Start the server**: `./start.sh`
2. **Open the page on your phone**: Bookmark it for quick access
3. **Join your meeting**: Audio should route through the virtual device

### During the Meeting

- Place your phone where you can see it
- Listen for questions
- Glance at AI-generated answers
- Adjust speed or turn off auto-speak as needed

### After the Meeting

- Press `Ctrl+C` in the terminal to stop the server
- Your answer history is cleared on restart (by design)

## 🔧 Troubleshooting

### "Audio device not found"

**Check available devices:**
```bash
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

**Update `.env` with exact device name:**
```env
AUDIO_DEVICE_NAME=Your Exact Device Name
```

### Phone can't connect

1. **Check WiFi**: Both devices on same network?
2. **Check firewall**: Port 8000 open?
3. **Find IP manually**:
   - macOS/Linux: `ifconfig | grep "inet "`
   - Windows: `ipconfig`

### No questions detected

1. **Check audio routing**: Is meeting audio captured?
2. **Check transcription**: Look for transcript in logs (set `LOG_LEVEL=DEBUG`)
3. **Test with obvious questions**: "What is the capital of France?"

### Slow transcription

**Use a smaller model:**
```env
WHISPER_MODEL_SIZE=tiny  # fastest
```

## 📊 What to Expect

### Performance

- **Question to Answer**: 2-5 seconds
- **Accuracy**: Depends on audio quality and Whisper model size
- **Cost**: ~$0.003 per question (Claude Sonnet 4)

### Limitations

- Only processes system audio (not your voice)
- Requires good audio quality for accurate transcription
- Works best with clear, well-formed questions
- Answers are intentionally brief (1-3 sentences)

## 🎓 Pro Tips

1. **Bookmark the phone page** - Add to home screen for instant access
2. **Test before important meetings** - Verify everything works
3. **Adjust VAD threshold** - If it's too sensitive to your voice
4. **Use base or small model** - Good balance of speed and accuracy
5. **Keep phone visible** - But not distracting
6. **Review answer history** - Most recent answer is always on top

## 📚 Next Steps

- Read the [full README](README.md) for detailed information
- Check [CONTRIBUTING.md](CONTRIBUTING.md) if you want to help improve it
- Customize settings in `.env` to fit your needs
- Share feedback and suggestions!

## ❓ Still Stuck?

- Check the [README troubleshooting section](README.md#-troubleshooting)
- Open an issue on GitHub
- Double-check each setup step above

---

**Enjoy your enhanced meeting experience!** 🎉
