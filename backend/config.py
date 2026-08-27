"""Configuration management for Backchannel AI — defaults tuned for low cost."""
import platform
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


# Resolve .env from project root even when launched from backend/
_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = _ROOT / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    # Match by substring — e.g. "CABLE Output" or "CABLE Output (VB-Audio Virtual Cable)"
    audio_device_name: str = Field("CABLE Output", env="AUDIO_DEVICE_NAME")
    # tiny = fastest & free (local). base only if you need more accuracy.
    whisper_model_size: str = Field("tiny", env="WHISPER_MODEL_SIZE")
    
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    
    # Rolling Whisper window: 5s with 1s overlap (hop = 4s)
    chunk_duration_seconds: float = Field(5.0, env="CHUNK_DURATION_SECONDS")
    audio_overlap_seconds: float = Field(1.0, env="AUDIO_OVERLAP_SECONDS")
    sample_rate: int = Field(16000, env="SAMPLE_RATE")
    
    vad_threshold: float = Field(0.02, env="VAD_THRESHOLD")
    vad_sample_rate: int = Field(16000, env="VAD_SAMPLE_RATE")
    
    # Haiku is ~10–20× cheaper than Sonnet for this use case
    claude_model: str = Field("claude-haiku-4-5-20251001", env="CLAUDE_MODEL")
    max_answer_tokens: int = Field(80, env="MAX_ANSWER_TOKENS")
    dedup_minutes: float = Field(5.0, env="DEDUP_MINUTES")
    
    log_level: str = Field("INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = str(_ENV_FILE) if _ENV_FILE.exists() else ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


def get_default_audio_device() -> str:
    """OS-aware fallback when AUDIO_DEVICE_NAME is empty."""
    system = platform.system()
    if system == "Darwin":
        return "BlackHole 2ch"
    if system == "Windows":
        return "CABLE Output"
    if system == "Linux":
        return "pulse"
    return "CABLE Output"


def get_settings() -> Settings:
    """Get application settings with smart defaults."""
    settings = Settings()
    if not (settings.audio_device_name or "").strip():
        settings.audio_device_name = get_default_audio_device()
    return settings
