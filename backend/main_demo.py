"""Demo version of Backchannel AI that works without audio hardware."""
import asyncio
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from pathlib import Path
import json

from config import get_settings
from demo_mode import DemoAudioSimulator
from qa_engine import QAEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

settings = get_settings()
logger.setLevel(settings.log_level)

demo_simulator: DemoAudioSimulator = None
qa_engine: QAEngine = None
active_connections: list[WebSocket] = []


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup resources."""
    global demo_simulator, qa_engine
    
    logger.info("=" * 80)
    logger.info("🎭 Starting Backchannel AI - DEMO MODE")
    logger.info("=" * 80)
    logger.info("")
    logger.info("⚠️  Running in DEMO mode - no audio hardware required")
    logger.info("📋 Will simulate meeting questions every 30 seconds")
    logger.info(f"🤖 Using Claude model: {settings.claude_model}")
    
    if settings.anthropic_api_key:
        logger.info("✅ API key configured - AI answers enabled")
    else:
        logger.warning("⚠️  No API key - will show mock answers only")
    logger.info("")
    
    # Only create QA engine if we have an API key
    if settings.anthropic_api_key and settings.anthropic_api_key != "your_api_key_here":
        qa_engine = QAEngine(
            api_key=settings.anthropic_api_key,
            model=settings.claude_model,
            max_tokens=settings.max_answer_tokens
        )
    else:
        qa_engine = None
    
    demo_simulator = DemoAudioSimulator(interval=30.0)
    await demo_simulator.start(on_transcript_ready=analyze_transcript)
    
    logger.info(f"✅ Server ready on http://{settings.host}:{settings.port}")
    logger.info(f"📱 Open http://<your-ip>:{settings.port} in your browser")
    logger.info("")
    logger.info("🎬 Demo will start in 5 seconds...")
    logger.info("=" * 80)
    
    yield
    
    logger.info("Shutting down demo mode...")
    if demo_simulator:
        demo_simulator.stop()


app = FastAPI(title="Backchannel AI - Demo Mode", lifespan=lifespan)


async def analyze_transcript(transcript: str):
    """Analyze transcript for questions and send answers to clients."""
    logger.info(f"🔍 Analyzing: {transcript}")
    
    if qa_engine:
        result = await qa_engine.process_transcript(transcript)
    else:
        # Mock answer for demo mode without API key
        from datetime import datetime
        result = {
            "question": transcript,
            "answer": f"[Demo Mode] This is a simulated answer to: '{transcript}'. In production, Claude AI would provide an intelligent response here.",
            "timestamp": datetime.now().isoformat()
        }
    
    if result:
        logger.info(f"✅ Answer generated: {result['answer'][:100]}...")
        await broadcast_qa(result)
    else:
        logger.info("ℹ️  No question detected or duplicate")


async def broadcast_qa(qa_data: dict):
    """Send Q&A to all connected clients."""
    message = json.dumps({"type": "qa", "data": qa_data})
    
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
            logger.info(f"📤 Sent Q&A to client")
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
        html_content = f.read()
    
    demo_banner = """
    <div style="position: fixed; top: 0; left: 0; right: 0; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; padding: 10px; text-align: center; font-weight: bold; z-index: 9999; box-shadow: 0 2px 10px rgba(0,0,0,0.2);">
        🎭 DEMO MODE - Simulating questions every 30 seconds
    </div>
    <style>
        .container { margin-top: 60px; }
    </style>
    """
    
    html_content = html_content.replace('<div class="container">', demo_banner + '<div class="container">')
    
    return HTMLResponse(content=html_content)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication."""
    await websocket.accept()
    active_connections.append(websocket)
    logger.info(f"📱 Client connected. Total connections: {len(active_connections)}")
    
    try:
        await websocket.send_text(json.dumps({
            "type": "connected",
            "message": "Connected to Backchannel AI (Demo Mode)"
        }))
        
        while True:
            data = await websocket.receive_text()
            logger.debug(f"Received from client: {data}")
    
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info(f"📱 Client disconnected. Total connections: {len(active_connections)}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in active_connections:
            active_connections.remove(websocket)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "mode": "demo",
        "connections": len(active_connections),
        "model": settings.claude_model,
        "demo_questions": len(DemoAudioSimulator.DEMO_QUESTIONS)
    }


@app.post("/demo/trigger")
async def trigger_demo_question():
    """Manually trigger a demo question (for testing)."""
    if demo_simulator and demo_simulator.is_running:
        question = demo_simulator.DEMO_QUESTIONS[
            demo_simulator.question_index % len(demo_simulator.DEMO_QUESTIONS)
        ]
        demo_simulator.question_index += 1
        
        await analyze_transcript(question)
        return {"status": "triggered", "question": question}
    
    return {"status": "error", "message": "Demo simulator not running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main_demo:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower()
    )
