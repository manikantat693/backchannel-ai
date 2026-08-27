"""System audio capture from virtual devices (VB-Cable / BlackHole).

Standalone device listing:
    python -m audio_capture
    # or from repo root:
    python backend/audio_capture.py
"""
from __future__ import annotations

import asyncio
import logging
import threading
from collections import deque
from typing import Callable, Optional

import numpy as np
import sounddevice as sd

logger = logging.getLogger(__name__)


def list_audio_devices() -> list[dict]:
    """Return all PortAudio devices with index, name, and I/O channel counts."""
    devices = sd.query_devices()
    result = []
    for idx, device in enumerate(devices):
        result.append(
            {
                "index": idx,
                "name": device["name"],
                "max_input_channels": int(device["max_input_channels"]),
                "max_output_channels": int(device["max_output_channels"]),
                "default_samplerate": float(device["default_samplerate"]),
                "hostapi": sd.query_hostapis(device["hostapi"])["name"],
            }
        )
    return result


def print_audio_devices() -> None:
    """Print input and output devices for human confirmation (e.g. CABLE Output)."""
    print("=" * 72)
    print("Available audio devices (sounddevice / PortAudio)")
    print("=" * 72)
    try:
        default_in, default_out = sd.default.device
    except Exception:
        default_in, default_out = None, None

    devices = list_audio_devices()
    print("\nINPUT devices (recording — use these for capture):\n")
    for d in devices:
        if d["max_input_channels"] <= 0:
            continue
        marker = "  <-- default input" if d["index"] == default_in else ""
        print(
            f"  [{d['index']}] {d['name']}"
            f"  (in={d['max_input_channels']}, {d['hostapi']}){marker}"
        )

    print("\nOUTPUT devices (playback):\n")
    for d in devices:
        if d["max_output_channels"] <= 0:
            continue
        marker = "  <-- default output" if d["index"] == default_out else ""
        print(
            f"  [{d['index']}] {d['name']}"
            f"  (out={d['max_output_channels']}, {d['hostapi']}){marker}"
        )
    print("\nLook for a name containing 'CABLE Output' under INPUT devices.")
    print("=" * 72)


def find_input_device_by_name(name_substring: str) -> Optional[int]:
    """Find first input device whose name contains name_substring (case-insensitive)."""
    needle = name_substring.lower().strip()
    for d in list_audio_devices():
        if d["max_input_channels"] <= 0:
            continue
        if needle in d["name"].lower():
            logger.info("Matched audio input device: [%s] %s", d["index"], d["name"])
            return d["index"]
    return None


class AudioCapture:
    """Capture system audio into rolling windows for Whisper (16 kHz mono).

    Default window: 5.0s with 1.0s overlap (hop = 4.0s).
    """

    def __init__(
        self,
        device_name: str,
        sample_rate: int = 16000,
        window_seconds: float = 5.0,
        overlap_seconds: float = 1.0,
        channels: int = 1,
    ):
        if overlap_seconds >= window_seconds:
            raise ValueError("overlap_seconds must be < window_seconds")

        self.device_name = device_name
        self.sample_rate = sample_rate
        self.window_seconds = window_seconds
        self.overlap_seconds = overlap_seconds
        self.channels = channels

        self.window_samples = int(sample_rate * window_seconds)
        self.hop_samples = int(sample_rate * (window_seconds - overlap_seconds))

        self._buffer: deque[float] = deque()
        self._buffer_lock = threading.Lock()
        self._stream: Optional[sd.InputStream] = None
        self.is_running = False
        self.resolved_device_name: Optional[str] = None
        self.resolved_device_index: Optional[int] = None

        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._queue: Optional[asyncio.Queue] = None
        self._worker_task: Optional[asyncio.Task] = None
        self._on_window: Optional[Callable[[np.ndarray], None]] = None

    def find_device(self) -> Optional[int]:
        """Resolve configured name substring to an input device index."""
        idx = find_input_device_by_name(self.device_name)
        if idx is None:
            logger.error("Could not find input device matching: %r", self.device_name)
            print_audio_devices()
            return None

        info = sd.query_devices(idx)
        self.resolved_device_index = idx
        self.resolved_device_name = info["name"]
        return idx

    def _audio_callback(self, indata, frames, time_info, status):  # noqa: ARG002
        if status:
            logger.warning("Audio callback status: %s", status)

        # Mono float32 in [-1, 1]
        if indata.ndim > 1:
            mono = indata[:, 0].copy() if indata.shape[1] >= 1 else indata.mean(axis=1)
        else:
            mono = indata.copy()

        with self._buffer_lock:
            self._buffer.extend(mono.tolist())
            # Cap runaway growth if consumer is slow (~30s max)
            max_keep = self.window_samples * 6
            while len(self._buffer) > max_keep:
                self._buffer.popleft()

    async def start(self, on_window_ready: Callable[[np.ndarray], None]) -> None:
        """Start capture and emit rolling windows to on_window_ready."""
        self._on_window = on_window_ready
        self._loop = asyncio.get_running_loop()
        self._queue = asyncio.Queue(maxsize=8)

        device_idx = self.find_device()
        if device_idx is None:
            raise ValueError(
                f"Audio device not found matching {self.device_name!r}. "
                "Check VB-Cable / BlackHole setup and run: python backend/audio_capture.py"
            )

        # Prefer mono; fall back to device max if mono open fails later
        max_in = int(sd.query_devices(device_idx)["max_input_channels"])
        open_channels = 1 if max_in >= 1 else max_in

        try:
            self._stream = sd.InputStream(
                device=device_idx,
                channels=open_channels,
                samplerate=self.sample_rate,
                dtype="float32",
                callback=self._audio_callback,
                blocksize=int(self.sample_rate * 0.1),
            )
            self._stream.start()
        except Exception as e:
            # Some Windows hosts only open cable devices at 2ch / 44100 — retry stereo→mono mix
            logger.warning("Primary stream open failed (%s); retrying stereo @ 44100→resample", e)
            self._stream = sd.InputStream(
                device=device_idx,
                channels=min(2, max_in),
                samplerate=44100,
                dtype="float32",
                callback=self._callback_44100_to_16k,
                blocksize=int(44100 * 0.1),
            )
            self._stream.start()

        self.is_running = True
        self._worker_task = asyncio.create_task(self._emit_windows())
        logger.info(
            "Audio capture started: device=%r index=%s window=%.1fs overlap=%.1fs",
            self.resolved_device_name,
            self.resolved_device_index,
            self.window_seconds,
            self.overlap_seconds,
        )

    def _callback_44100_to_16k(self, indata, frames, time_info, status):  # noqa: ARG002
        """Fallback when device won't open at 16 kHz — downsample into the same buffer."""
        if status:
            logger.warning("Audio callback status: %s", status)

        if indata.ndim > 1:
            mono = indata.mean(axis=1)
        else:
            mono = indata[:, 0] if indata.ndim == 2 else indata

        # Simple decimate 44100 → 16000 (ratio ≈ 2.756)
        ratio = 44100 / 16000
        n_out = int(len(mono) / ratio)
        indices = (np.arange(n_out) * ratio).astype(np.int64)
        indices = np.clip(indices, 0, len(mono) - 1)
        resampled = mono[indices].astype(np.float32)

        with self._buffer_lock:
            self._buffer.extend(resampled.tolist())
            max_keep = self.window_samples * 6
            while len(self._buffer) > max_keep:
                self._buffer.popleft()

    def _pop_window(self) -> Optional[np.ndarray]:
        with self._buffer_lock:
            if len(self._buffer) < self.window_samples:
                return None
            data = list(self._buffer)[: self.window_samples]
            # Advance by hop; keep overlap samples
            for _ in range(self.hop_samples):
                if self._buffer:
                    self._buffer.popleft()
            return np.asarray(data, dtype=np.float32)

    async def _emit_windows(self) -> None:
        """Poll the ring buffer and hand windows to the consumer (serialized)."""
        while self.is_running:
            window = self._pop_window()
            if window is None:
                await asyncio.sleep(0.05)
                continue

            if not self._on_window:
                continue

            try:
                # Run consumer off the event loop if it is sync (transcription)
                await asyncio.to_thread(self._on_window, window)
            except Exception as e:
                logger.error("Error in audio window callback: %s", e)

    def stop(self) -> None:
        self.is_running = False
        if self._worker_task and not self._worker_task.done():
            self._worker_task.cancel()
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception as e:
                logger.warning("Error closing audio stream: %s", e)
            self._stream = None
        logger.info("Audio capture stopped")


if __name__ == "__main__":
    print_audio_devices()
