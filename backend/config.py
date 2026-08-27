"""Configuration management for Backchannel AI."""
import os
import platform
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    audio_device_name: Optional[str] = Field(None, env="AUDIO_DEVICE_NAME")
    whisper_model_size: str = Field("base", env="WHISPER_MODEL_SIZE")
    
    host: str = Field("0.0.0.0", env="HOST")
    port: int = Field(8000, env="PORT")
    
    chunk_duration_seconds: float = Field(5.0, env="CHUNK_DURATION_SECONDS")
    sample_rate: int = Field(16000, env="SAMPLE_RATE")
    
    vad_threshold: float = Field(0.5, env="VAD_THRESHOLD")
    vad_sample_rate: int = Field(16000, env="VAD_SAMPLE_RATE")
    
    claude_model: str = Field("claude-sonnet-4-20250514", env="CLAUDE_MODEL")
    max_answer_tokens: int = Field(150, env="MAX_ANSWER_TOKENS")
    
    log_level: str = Field("INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


def get_default_audio_device() -> str:
    """Auto-detect the appropriate audio device based on OS."""
    system = platform.system()
    
    if system == "Darwin":  # macOS
        return "BlackHole 2ch"
    elif system == "Windows":
        return "CABLE Output (VB-Audio Virtual Cable)"
    elif system == "Linux":
        return "pulse"
    
    return "default"


def get_settings() -> Settings:
    """Get application settings with smart defaults."""
    settings = Settings()
    
    if not settings.audio_device_name:
        settings.audio_device_name = get_default_audio_device()
    
    return settings
