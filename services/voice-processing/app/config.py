"""
Configuration for Voice Processing Service
"""

import os
from typing import List
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Voice Processing Service settings"""
    
    # Application
    app_name: str = "MandiAI Voice Processing Service"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database
    database_url: str = os.getenv("DATABASE_URL", "postgresql://mandi_user:mandi_password@localhost:5432/mandi_ai")
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Voice Processing
    supported_languages: List[str] = [
        "hi", "en", "ta", "te", "bn", "mr", "gu", "kn", "ml", "pa"
    ]
    
    # Audio settings
    audio_sample_rate: int = 16000
    audio_channels: int = 1
    audio_format: str = "wav"
    max_audio_duration: int = 300  # seconds
    
    # Speech Recognition
    speech_confidence_threshold: float = 0.7
    speech_timeout: int = 10  # seconds
    
    # Text-to-Speech
    tts_speed: float = 1.0
    tts_volume: float = 0.9
    
    # External APIs
    google_speech_api_key: str = os.getenv("GOOGLE_SPEECH_API_KEY", "")
    azure_speech_key: str = os.getenv("AZURE_SPEECH_KEY", "")
    azure_speech_region: str = os.getenv("AZURE_SPEECH_REGION", "")
    
    class Config:
        env_file = ".env"


settings = Settings()