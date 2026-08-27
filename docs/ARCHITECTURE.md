# 🏗️ Backchannel AI - Architecture

This document provides a detailed technical overview of Backchannel AI's architecture.

## System Overview

Backchannel AI is built on a **real-time audio processing pipeline** with four main stages:

```
┌─────────────────────────────────────────────────────────────────┐
│                        AUDIO CAPTURE                             │
│  Virtual Device → Rolling Buffer → Chunking → Processing Queue   │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                       TRANSCRIPTION                              │
│   Whisper Model → VAD Filtering → Text Output → Quality Check   │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    QUESTION DETECTION                            │
│  Claude API → Context Analysis → Deduplication → Answer Gen     │
└─────────────────┬───────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DELIVERY & PRESENTATION                       │
│   WebSocket → Mobile UI → Text-to-Speech → User Feedback        │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                   PARALLEL: VAD MONITORING                       │
│         Local Mic → RMS Analysis → Speaking Detection           │
│         (Pauses pipeline while user is speaking)                 │
└─────────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Audio Capture (`audio_capture.py`)

**Purpose**: Capture system audio from virtual audio devices efficiently.

**Key Features**:
- Uses `sounddevice` for cross-platform audio capture
- Implements rolling buffer for overlapping chunks (50% overlap)
- Non-blocking async processing
- Automatic device detection and validation

**Technical Details**:
```python
class AudioCapture:
    buffer: deque          # Rolling buffer with max size
    chunk_size: int        # Samples per chunk (sample_rate * duration)
    stream: InputStream    # sounddevice audio stream
    callback: Callable     # Async chunk processor
```

**Flow**:
1. Continuously capture audio from virtual device
2. Store in rolling deque buffer
3. When buffer reaches chunk_size, extract chunk
4. Keep 50% overlap by sliding the window
5. Send chunk to callback for processing

**Why overlapping chunks?**
- Prevents missing questions that span chunk boundaries
- Improves transcription quality at edges
- Small memory overhead (2x buffer size)

### 2. Transcription (`transcribe.py`)

**Purpose**: Convert audio chunks to text using Whisper.

**Key Features**:
- Uses `faster-whisper` for efficient inference
- Built-in VAD for silence filtering
- Thread-safe model access
- Automatic audio normalization

**Technical Details**:
```python
class Transcriber:
    model: WhisperModel    # faster-whisper model instance
    lock: threading.Lock   # Thread safety for model access
```

**Processing Pipeline**:
1. Receive audio chunk (numpy array)
2. Normalize to float32 [-1, 1] range
3. Apply Whisper VAD to filter silence
4. Transcribe with language hint ("en")
5. Concatenate segments into full text
6. Return cleaned transcript

**Model Sizes**:
| Model  | Speed | Accuracy | Memory | Use Case |
|--------|-------|----------|--------|----------|
| tiny   | Fast  | Basic    | ~1GB   | Testing |
| base   | Good  | Good     | ~1.5GB | Recommended |
| small  | OK    | Better   | ~2GB   | High accuracy |
| medium | Slow  | Best     | ~5GB   | Critical accuracy |

### 3. Voice Activity Detection (`vad.py`)

**Purpose**: Detect when the user is speaking (NOT meeting participants).

**Key Features**:
- Separate audio stream from local microphone
- RMS (Root Mean Square) energy analysis
- Thread-safe speaking state
- Configurable threshold

**Technical Details**:
```python
class VoiceActivityDetector:
    threshold: float       # RMS energy threshold
    is_speaking: bool      # Current speaking state
    lock: threading.Lock   # Thread-safe state access
```

**How it works**:
1. Capture audio from local microphone (separate stream)
2. Calculate RMS energy of each audio frame
3. Compare to threshold
4. Update `is_speaking` state with lock
5. Main pipeline checks state before processing

**Why separate from main audio?**
- System audio = meeting audio (what others say)
- Local mic = your voice
- We want to detect YOUR voice to pause processing
- Prevents answering questions you're already responding to

### 4. QA Engine (`qa_engine.py`)

**Purpose**: Detect questions and generate answers using Claude API.

**Key Features**:
- Context-aware question detection
- Smart deduplication (hash-based)
- Concise answer generation
- Time-based cache expiration

**Technical Details**:
```python
class QAEngine:
    client: Anthropic           # Anthropic API client
    recent_questions: Dict      # Hash → timestamp mapping
    dedup_window: timedelta     # Cache expiration (2 min)
```

**Processing Flow**:
1. Receive transcript chunk
2. Hash the text (normalized)
3. Check if recently processed (< 2 min)
4. If duplicate, skip
5. If new, send to Claude API
6. Parse response ("NONE" or actual answer)
7. Store hash with current timestamp
8. Return Q&A dict or None

**System Prompt Design**:
```
Goal: Detect questions and provide brief answers
Format: If question → answer in 1-3 sentences
        If no question → respond "NONE"
Focus: Questions directed at group or individuals
```

**Deduplication Strategy**:
- Hash: MD5 of normalized text (whitespace collapsed, lowercase)
- Window: 2 minutes (configurable)
- Cleanup: Automatic expiration of old hashes
- Result: Same question won't be answered twice in 2 minutes

### 5. Main Application (`main.py`)

**Purpose**: FastAPI server orchestrating all components.

**Key Features**:
- Lifespan context management
- WebSocket server for real-time updates
- Health check endpoint
- Async processing pipeline

**Architecture**:
```python
FastAPI App
├── Lifespan Context
│   ├── Initialize transcriber
│   ├── Initialize QA engine
│   ├── Start VAD
│   └── Start audio capture
├── WebSocket Handler
│   ├── Accept connections
│   ├── Maintain connection list
│   └── Broadcast Q&A updates
└── HTTP Endpoints
    ├── GET / → Serve frontend
    └── GET /health → Status check
```

**Processing Pipeline**:
```python
audio_chunk → process_audio_chunk()
    ├── Check VAD (user speaking?)
    │   ├── Yes → Skip chunk
    │   └── No → Continue
    ├── Transcribe chunk
    ├── analyze_transcript()
    │   ├── QA engine processing
    │   ├── Question detection
    │   └── Answer generation
    └── broadcast_qa()
        └── Send to all WebSocket clients
```

### 6. Configuration (`config.py`)

**Purpose**: Centralized configuration with smart defaults.

**Key Features**:
- Pydantic-based settings
- Environment variable loading
- OS-specific auto-detection
- Type validation

**Auto-Configuration Logic**:
```python
def get_default_audio_device():
    if OS == "Darwin":  # macOS
        return "BlackHole 2ch"
    elif OS == "Windows":
        return "CABLE Output (VB-Audio Virtual Cable)"
    else:  # Linux
        return "pulse"
```

### 7. Frontend (`frontend/index.html`)

**Purpose**: Mobile-friendly Progressive Web App.

**Key Features**:
- Vanilla JavaScript (no frameworks)
- WebSocket client with auto-reconnect
- Web Speech Synthesis API
- Responsive CSS with animations
- Offline-capable (PWA ready)

**Architecture**:
```javascript
WebSocket Client
├── Connection Management
│   ├── Auto-connect on load
│   ├── Reconnect on disconnect
│   └── Status indicator
├── Message Handling
│   ├── Parse JSON messages
│   ├── Update UI with Q&A
│   └── Trigger auto-speak
└── User Controls
    ├── Speech rate selector
    ├── Auto-speak toggle
    └── Manual speak button
```

**UI Components**:
- **Header**: Status indicator with connection dot
- **Controls**: Speech speed buttons, auto-speak toggle
- **Feed**: Scrolling list of Q&A cards
- **Cards**: Question (blue box) + Answer + Speak button

## Data Flow

### Happy Path: Question → Answer → Phone

```
1. Meeting Participant asks: "What's the deadline for this project?"
   │
   ├─→ System audio routes through BlackHole
   │
2. AudioCapture receives audio chunk (5 seconds)
   │
   ├─→ Stores in rolling buffer
   ├─→ Extracts chunk when full
   │
3. VAD checks: "Is user speaking?"
   │
   ├─→ No → Continue
   │
4. Transcriber processes audio
   │
   ├─→ Whisper transcribes: "What's the deadline for this project?"
   │
5. QA Engine receives transcript
   │
   ├─→ Hash: "7a3f9c2..."
   ├─→ Check recent_questions: Not found
   ├─→ Send to Claude API
   │
6. Claude API responds
   │
   ├─→ Detects question: YES
   ├─→ Generates answer: "The project deadline is March 15th..."
   │
7. QA Engine stores hash and returns Q&A
   │
   ├─→ recent_questions["7a3f9c2..."] = now()
   │
8. Main app broadcasts to WebSocket clients
   │
   ├─→ Message: {"type": "qa", "data": {...}}
   │
9. Frontend receives message
   │
   ├─→ Creates Q&A card
   ├─→ Adds to feed (top)
   ├─→ Auto-speak enabled?
   │   ├─→ Yes → Speak answer immediately
   │   └─→ No → Wait for user tap
   │
10. Phone speaks: "The project deadline is March 15th..."
```

### Edge Cases

#### User is Speaking
```
Audio Chunk → VAD detects speaking → Skip processing → Wait for next chunk
```

#### Duplicate Question
```
Transcript → Hash → Check cache → Found in recent_questions → Skip API call
```

#### WebSocket Disconnected
```
Phone loses WiFi → Disconnect event → Auto-reconnect timer (3s) → Reconnect
```

#### No Question Detected
```
Transcript → Claude API → Response: "NONE" → No broadcast → Wait for next chunk
```

## Performance Characteristics

### Latency Breakdown

| Stage | Time | Notes |
|-------|------|-------|
| Audio capture | 5s | Chunk duration (configurable) |
| Transcription | 0.5-2s | Depends on model size |
| QA processing | 1-3s | Claude API latency |
| WebSocket delivery | <100ms | Local network |
| Text-to-speech | Variable | Depends on answer length |
| **Total** | **~7-10s** | From question to phone speaking |

### Resource Usage

**CPU**:
- Idle: ~5-10%
- Transcribing: 20-50% (depends on model)
- Peak: 60-80% (with large model)

**Memory**:
- Base: ~500MB
- With tiny model: ~1GB
- With base model: ~1.5GB
- With small model: ~2GB
- With medium model: ~5GB

**Network**:
- Outbound: ~10KB per question (API)
- Inbound: ~5KB per answer (API)
- WebSocket: <1KB per message

### Scalability

**Current Design**:
- Single meeting, single user
- One transcription pipeline
- Multiple phone connections supported
- In-memory state (no persistence)

**Potential Scale-Up**:
- Multi-user: Separate pipeline per user
- Multi-meeting: Multiple audio capture instances
- Persistence: Add database for history
- Distributed: Separate transcription workers

## Security Considerations

### Data Privacy

- **Local Processing**: Whisper runs entirely on your machine
- **API Calls**: Only text transcripts sent to Claude API
- **No Recording**: Audio is not saved to disk
- **No Persistence**: Q&A history cleared on restart
- **Network**: WebSocket over local WiFi (not encrypted by default)

### Recommendations for Production

1. **HTTPS/WSS**: Use TLS for WebSocket connections
2. **Authentication**: Add API key or OAuth for phone access
3. **Rate Limiting**: Prevent API abuse
4. **Audit Logging**: Track API calls and errors
5. **Secrets Management**: Use proper key management (not .env)

## Error Handling

### Graceful Degradation

1. **Audio Device Not Found**:
   - List available devices
   - Prompt user to configure
   - Don't crash, exit gracefully

2. **Whisper Model Load Failure**:
   - Log error with details
   - Suggest smaller model
   - Exit with error code

3. **Claude API Error**:
   - Log error
   - Skip this chunk
   - Continue with next chunk
   - Don't crash the whole pipeline

4. **WebSocket Disconnect**:
   - Remove from client list
   - Log disconnect
   - Client auto-reconnects
   - Server keeps running

5. **VAD Failure**:
   - Log warning
   - Continue without VAD
   - Process all chunks

## Testing Strategy

### Unit Tests (Future)
- Audio capture buffer logic
- Transcription normalization
- QA engine deduplication
- WebSocket message format

### Integration Tests (Future)
- End-to-end pipeline
- Audio file → Transcript → Q&A
- WebSocket connection lifecycle
- Error handling scenarios

### Manual Testing (Current)
- Audio routing configuration
- Transcription accuracy
- Question detection quality
- Phone interface responsiveness
- VAD sensitivity

## Future Architecture Improvements

### Planned Enhancements

1. **Persistent Storage**:
   - SQLite for answer history
   - User preferences
   - Session logs

2. **Multi-Language**:
   - Language detection
   - Translation support
   - Multi-language TTS

3. **Better Context**:
   - Rolling transcript window
   - Speaker identification
   - Topic tracking

4. **Confidence Scoring**:
   - Answer quality estimation
   - Alternative answer suggestions
   - User feedback loop

5. **Cloud Deployment**:
   - Docker containerization
   - Cloud hosting support
   - Distributed architecture

---

**Questions about architecture?** Open an issue or discussion on GitHub!
