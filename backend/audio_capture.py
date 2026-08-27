"""System audio capture from virtual audio devices."""
import asyncio
import logging
import numpy as np
import sounddevice as sd
from typing import Optional, Callable
from collections import deque

logger = logging.getLogger(__name__)


class AudioCapture:
    """Captures system audio from a virtual audio device."""
    
    def __init__(
        self,
        device_name: str,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_duration: float = 5.0
    ):
        self.device_name = device_name
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_duration = chunk_duration
        self.chunk_size = int(sample_rate * chunk_duration)
        
        self.buffer = deque(maxlen=self.chunk_size * 2)
        self.stream: Optional[sd.InputStream] = None
        self.is_running = False
        self.callback: Optional[Callable] = None
        
    def _audio_callback(self, indata, frames, time_info, status):
        """Called by sounddevice for each audio chunk."""
        if status:
            logger.warning(f"Audio callback status: {status}")
        
        audio_data = indata[:, 0] if self.channels == 1 else indata.mean(axis=1)
        self.buffer.extend(audio_data)
        
    def find_device(self) -> Optional[int]:
        """Find the audio device by name."""
        devices = sd.query_devices()
        
        for idx, device in enumerate(devices):
            if self.device_name.lower() in device['name'].lower():
                if device['max_input_channels'] > 0:
                    logger.info(f"Found audio device: {device['name']} (index: {idx})")
                    return idx
        
        logger.error(f"Could not find audio device: {self.device_name}")
        logger.info("Available input devices:")
        for idx, device in enumerate(devices):
            if device['max_input_channels'] > 0:
                logger.info(f"  [{idx}] {device['name']}")
        
        return None
    
    async def start(self, on_chunk_ready: Callable[[np.ndarray], None]):
        """Start capturing audio."""
        self.callback = on_chunk_ready
        device_idx = self.find_device()
        
        if device_idx is None:
            raise ValueError(f"Audio device '{self.device_name}' not found")
        
        self.stream = sd.InputStream(
            device=device_idx,
            channels=self.channels,
            samplerate=self.sample_rate,
            callback=self._audio_callback,
            blocksize=int(self.sample_rate * 0.1)
        )
        
        self.stream.start()
        self.is_running = True
        logger.info(f"Audio capture started on device: {self.device_name}")
        
        asyncio.create_task(self._process_chunks())
    
    async def _process_chunks(self):
        """Process audio chunks and send to callback."""
        while self.is_running:
            if len(self.buffer) >= self.chunk_size:
                chunk = np.array(list(self.buffer)[:self.chunk_size])
                self.buffer = deque(list(self.buffer)[self.chunk_size // 2:], maxlen=self.chunk_size * 2)
                
                if self.callback:
                    try:
                        await asyncio.to_thread(self.callback, chunk)
                    except Exception as e:
                        logger.error(f"Error in audio chunk callback: {e}")
            
            await asyncio.sleep(0.1)
    
    def stop(self):
        """Stop capturing audio."""
        self.is_running = False
        if self.stream:
            self.stream.stop()
            self.stream.close()
            logger.info("Audio capture stopped")
