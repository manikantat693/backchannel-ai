"""Main FastAPI application for Backchannel AI."""
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import json

from config import get_settings
from audio_capture import AudioCapture
from transcribe import Transcriber
from vad import VoiceActivityDetector
from qa_engine import QAEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

settings = get_settings()
logger.setLevel(settings.log_level)

audio_capture: AudioCapture = None
transcriber: Transcriber = None
vad: VoiceActivityDetector = None
qa_engine: QAEngine = None
active_connections: list[WebSocket] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources."""
    global audio_capture, transcriber, vad, qa_engine
    
    logger.info("Starting Backchannel AI...")
    logger.info(f"Audio device: {settings.audio_device_name}")
    logger.info(f"Whisper model: {settings.whisper_model_size}")
    logger.info(f"Claude model: {settings.claude_model}")
    
    if not settings.anthropic_api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is required for production mode. "
            "Set it in .env, or run demo mode: python3 backend/main_demo.py"
        )

    transcriber = Transcriber(model_size=settings.whisper_model_size)
    qa_engine = QAEngine(
        api_key=settings.anthropic_api_key,
        model=settings.claude_model,
        max_tokens=settings.max_answer_tokens,
        dedup_minutes=settings.dedup_minutes,
    )
    vad = VoiceActivityDetector(threshold=settings.vad_threshold)
    vad.start()
    
    audio_capture = AudioCapture(
        device_name=settings.audio_device_name,
        sample_rate=settings.sample_rate,
        chunk_duration=settings.chunk_duration_seconds
    )
    
    await audio_capture.start(on_chunk_ready=process_audio_chunk)
    
    logger.info(f"Server started on http://{settings.host}:{settings.port}")
    logger.info(f"Open http://<your-local-ip>:{settings.port} on your phone")
    
    yield
    
    logger.info("Shutting down...")
    if audio_capture:
        audio_capture.stop()
    if vad:
        vad.stop()


app = FastAPI(title="Backchannel AI", lifespan=lifespan)


def process_audio_chunk(audio_chunk):
    """Process audio chunk: transcribe and analyze for questions."""
    if vad and vad.is_user_speaking():
        logger.debug("User is speaking, skipping this chunk")
        return
    
    transcript = transcriber.transcribe_chunk(audio_chunk, settings.sample_rate)
    
    if transcript:
        asyncio.create_task(analyze_transcript(transcript))


async def analyze_transcript(transcript: str):
    """Analyze transcript for questions and send answers to clients."""
    result = await qa_engine.process_transcript(transcript)
    
    if result:
        await broadcast_qa(result)


async def broadcast_qa(qa_data: dict):
    """Send Q&A to all connected clients."""
    message = json.dumps({"type": "qa", "data": qa_data})
    
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
            logger.info(f"Sent Q&A to client")
        except Exception as e:
            logger.error(f"Error sending to client: {e}")
            disconnected.append(connection)
    
    for conn in disconnected:
        active_connections.remove(conn)


@app.get("/")
async def get_index():
    """Serve the frontend HTML."""
    html_path = Path(__file__).parent.parent / "frontend" / "index.html"
    
    if not html_path.exists():
        return HTMLResponse(content="<h1>Frontend not found</h1>", status_code=404)
    
    with open(html_path, "r") as f:
        return HTMLResponse(content=f.read())


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication."""
    await websocket.accept()
    active_connections.append(websocket)
    logger.info(f"Client connected. Total connections: {len(active_connections)}")
    
    try:
        await websocket.send_text(json.dumps({
            "type": "connected",
            "message": "Connected to Backchannel AI"
        }))
        
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from client: {data}")
    
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"Client disconnected. Total connections: {len(active_connections)}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "connections": len(active_connections),
        "audio_device": settings.audio_device_name,
        "model": settings.claude_model
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower()
    )
