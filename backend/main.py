"""Main FastAPI application for Backchannel AI — LIVE system audio mode."""
from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

from audio_capture import AudioCapture, find_input_device_by_name, list_audio_devices
from config import get_settings
from qa_engine import QAEngine
from transcribe import Transcriber

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()
logger.setLevel(settings.log_level)

audio_capture: Optional[AudioCapture] = None
transcriber: Optional[Transcriber] = None
qa_engine: Optional[QAEngine] = None
active_connections: list[WebSocket] = []
main_loop: Optional[asyncio.AbstractEventLoop] = None

# Runtime status for UI banner / health
app_status: dict = {
    "mode": "live",
    "listening": False,
    "audio_error": None,
    "audio_device_resolved": None,
    "last_transcript": None,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start live capture → Whisper → existing QA engine (no demo timer, no VAD)."""
    global audio_capture, transcriber, qa_engine, main_loop

    main_loop = asyncio.get_running_loop()

    logger.info("=" * 72)
    logger.info("Starting Backchannel AI — LIVE (system audio)")
    logger.info("Audio device name filter: %r", settings.audio_device_name)
    logger.info("Whisper model: %s", settings.whisper_model_size)
    logger.info("Claude model: %s", settings.claude_model)
    logger.info("=" * 72)

    # Load Whisper regardless — needed for the YouTube / VB-Cable test path
    transcriber = Transcriber(model_size=settings.whisper_model_size)

    if settings.anthropic_api_key and settings.anthropic_api_key != "your_api_key_here":
        qa_engine = QAEngine(
            api_key=settings.anthropic_api_key,
            model=settings.claude_model,
            max_tokens=settings.max_answer_tokens,
            dedup_minutes=settings.dedup_minutes,
        )
    else:
        qa_engine = None
        logger.warning(
            "No ANTHROPIC_API_KEY — live transcription will still run; "
            "Q&A answers are disabled until a key is set."
        )

    # Fail soft if CABLE Output is missing so the UI can show an error banner
    matched = find_input_device_by_name(settings.audio_device_name)
    if matched is None:
        app_status["listening"] = False
        app_status["audio_error"] = (
            f"Audio device not found matching {settings.audio_device_name!r} — "
            "check VB-Cable setup (CABLE Output must be a recording device). "
            "Run: python backend/audio_capture.py"
        )
        logger.error(app_status["audio_error"])
        for d in list_audio_devices():
            if d["max_input_channels"] > 0:
                logger.error("  available input [%s] %s", d["index"], d["name"])
    else:
        audio_capture = AudioCapture(
            device_name=settings.audio_device_name,
            sample_rate=settings.sample_rate,
            window_seconds=settings.chunk_duration_seconds,
            overlap_seconds=settings.audio_overlap_seconds,
        )
        try:
            await audio_capture.start(on_window_ready=process_audio_window)
            app_status["listening"] = True
            app_status["audio_error"] = None
            app_status["audio_device_resolved"] = audio_capture.resolved_device_name
            logger.info(
                "LIVE listening on %r",
                audio_capture.resolved_device_name,
            )
        except Exception as e:
            app_status["listening"] = False
            app_status["audio_error"] = (
                f"Audio device not found / failed to open — check VB-Cable setup ({e})"
            )
            logger.exception("Failed to start audio capture")
            audio_capture = None

    logger.info("Server on http://%s:%s", settings.host, settings.port)
    logger.info("Open http://<your-local-ip>:%s on your phone / browser", settings.port)

    yield

    logger.info("Shutting down...")
    if audio_capture:
        audio_capture.stop()


app = FastAPI(title="Backchannel AI", lifespan=lifespan)


def process_audio_window(audio_window) -> None:
    """Sync callback (runs in a worker thread): transcribe, then schedule QA."""
    if not transcriber:
        return

    transcript = transcriber.transcribe_chunk(audio_window, settings.sample_rate)
    if not transcript:
        return

    logger.info("Transcript: %s", transcript[:200])
    app_status["last_transcript"] = transcript

    if main_loop is None:
        logger.error("No main event loop — cannot forward transcript")
        return

    asyncio.run_coroutine_threadsafe(_handle_transcript(transcript), main_loop)


async def _handle_transcript(transcript: str) -> None:
    """Push live transcript to clients; feed existing QA engine unchanged."""
    await broadcast(
        {
            "type": "transcript",
            "data": {
                "text": transcript,
                "timestamp": datetime.now().isoformat(),
            },
        }
    )

    if not qa_engine:
        return

    result = await qa_engine.process_transcript(transcript)
    if result:
        await broadcast({"type": "qa", "data": result})


async def broadcast(message: dict) -> None:
    """Send JSON to all connected WebSocket clients."""
    payload = json.dumps(message)
    disconnected: list[WebSocket] = []
    for connection in active_connections:
        try:
            await connection.send_text(payload)
        except Exception as e:
            logger.error("Error sending to client: %s", e)
            disconnected.append(connection)
    for conn in disconnected:
        if conn in active_connections:
            active_connections.remove(conn)


def _banner_html() -> str:
    if app_status.get("audio_error"):
        text = f"Audio device not found — check VB-Cable setup ({settings.audio_device_name})"
        bg = "linear-gradient(135deg, #c0392b 0%, #e74c3c 100%)"
    elif app_status.get("listening"):
        device = app_status.get("audio_device_resolved") or settings.audio_device_name
        text = f"LIVE — listening to system audio ({device})"
        bg = "linear-gradient(135deg, #11998e 0%, #38ef7d 100%)"
    else:
        text = "Starting audio capture…"
        bg = "linear-gradient(135deg, #636e72 0%, #b2bec3 100%)"

    return f"""
    <div id="live-banner" style="position: fixed; top: 0; left: 0; right: 0; background: {bg}; color: white; padding: 10px 14px; text-align: center; font-weight: 700; z-index: 9999; box-shadow: 0 2px 10px rgba(0,0,0,0.2); font-size: 0.95rem;">
        {text}
    </div>
    <style>.container {{ margin-top: 56px; }}</style>
    """


@app.get("/")
async def get_index():
    """Serve the frontend with LIVE / error banner injected."""
    html_path = Path(__file__).parent.parent / "frontend" / "index.html"
    if not html_path.exists():
        return HTMLResponse(content="<h1>Frontend not found</h1>", status_code=404)

    html_content = html_path.read_text(encoding="utf-8")
    # Prefer a dedicated marker if present; otherwise inject before container
    if '<div class="container">' in html_content:
        html_content = html_content.replace(
            '<div class="container">',
            _banner_html() + '<div class="container">',
            1,
        )
    return HTMLResponse(content=html_content)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    logger.info("Client connected. Total: %s", len(active_connections))

    try:
        await websocket.send_text(
            json.dumps(
                {
                    "type": "connected",
                    "message": "Connected to Backchannel AI (LIVE)",
                    "status": {
                        "listening": app_status["listening"],
                        "audio_error": app_status["audio_error"],
                        "audio_device": app_status["audio_device_resolved"],
                    },
                }
            )
        )
        while True:
            data = await websocket.receive_text()
            logger.debug("Received from client: %s", data)
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
        logger.info("Client disconnected. Total: %s", len(active_connections))
    except Exception as e:
        logger.error("WebSocket error: %s", e)
        if websocket in active_connections:
            active_connections.remove(websocket)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy" if app_status["listening"] else "degraded",
        "mode": "live",
        "listening": app_status["listening"],
        "audio_error": app_status["audio_error"],
        "audio_device_configured": settings.audio_device_name,
        "audio_device_resolved": app_status["audio_device_resolved"],
        "connections": len(active_connections),
        "qa_enabled": qa_engine is not None,
        "model": settings.claude_model,
        "last_transcript": app_status["last_transcript"],
    }


@app.get("/devices")
async def devices():
    """JSON list of audio devices (same data as the CLI helper)."""
    return {"devices": list_audio_devices()}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
    )
