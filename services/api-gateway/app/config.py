"""
Configuration for API Gateway
"""

import os
from pydantic import BaseSettings


class Settings(BaseSettings):
    """API Gateway settings"""
    
    # Application
    app_name: str = "MandiAI API Gateway"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Redis
    redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    
    # Security
    secret_key: str = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
    algorithm: str = "HS256"
    
    # Rate limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds
    
    # Service timeouts
    service_timeout: int = 30  # seconds
    
    # CORS
    cors_origins: list = ["*"]
    
    class Config:
        env_file = ".env"


settings = Settings()