"""Real-time transcription using faster-whisper."""
import logging
import numpy as np
from faster_whisper import WhisperModel
from typing import Optional
import threading

logger = logging.getLogger(__name__)


class Transcriber:
    """Real-time audio transcription using Whisper."""
    
    def __init__(self, model_size: str = "base", device: str = "cpu"):
        self.model_size = model_size
        self.device = device
        self.model: Optional[WhisperModel] = None
        self.lock = threading.Lock()
        
        logger.info(f"Initializing Whisper model: {model_size} on {device}")
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model."""
        try:
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type="int8" if self.device == "cpu" else "float16"
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    
    def transcribe_chunk(self, audio_chunk: np.ndarray, sample_rate: int = 16000) -> str:
        """Transcribe an audio chunk to text."""
        if self.model is None:
            logger.error("Whisper model not loaded")
            return ""
        
        if len(audio_chunk) == 0:
            return ""
        
        audio_float32 = audio_chunk.astype(np.float32)
        
        if np.abs(audio_float32).max() > 1.0:
            audio_float32 = audio_float32 / 32768.0
        
        try:
            with self.lock:
                segments, info = self.model.transcribe(
                    audio_float32,
                    language="en",
                    vad_filter=True,
                    vad_parameters=dict(
                        threshold=0.5,
                        min_speech_duration_ms=250,
                        min_silence_duration_ms=500
                    )
                )
                
                text = " ".join([segment.text.strip() for segment in segments])
                
                if text:
                    logger.debug(f"Transcribed: {text}")
                
                return text.strip()
        
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return ""
