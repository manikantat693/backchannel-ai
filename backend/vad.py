"""Voice Activity Detection for local microphone."""
import logging
import numpy as np
import sounddevice as sd
from typing import Optional
import threading

logger = logging.getLogger(__name__)


class VoiceActivityDetector:
    """Detects when the user is speaking via their microphone."""
    
    def __init__(
        self,
        threshold: float = 0.02,
        sample_rate: int = 16000,
        check_interval: float = 0.1
    ):
        self.threshold = threshold
        self.sample_rate = sample_rate
        self.check_interval = check_interval
        self.is_speaking = False
        self.stream: Optional[sd.InputStream] = None
        self.running = False
        self.lock = threading.Lock()
    
    def _audio_callback(self, indata, frames, time_info, status):
        """Process microphone audio to detect speech."""
        if status:
            logger.debug(f"VAD audio status: {status}")
        
        audio = indata[:, 0] if indata.shape[1] > 0 else indata
        rms = np.sqrt(np.mean(audio**2))
        
        with self.lock:
            self.is_speaking = rms > self.threshold
    
    def start(self):
        """Start voice activity detection."""
        try:
            self.stream = sd.InputStream(
                channels=1,
                samplerate=self.sample_rate,
                callback=self._audio_callback,
                blocksize=int(self.sample_rate * self.check_interval)
            )
            self.stream.start()
            self.running = True
            logger.info("Voice activity detection started")
        except Exception as e:
            logger.error(f"Failed to start VAD: {e}")
            logger.warning("Continuing without VAD - all questions will be processed")
    
    def stop(self):
        """Stop voice activity detection."""
        self.running = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
            logger.info("Voice activity detection stopped")
    
    def is_user_speaking(self) -> bool:
        """Check if the user is currently speaking."""
        with self.lock:
            return self.is_speaking
