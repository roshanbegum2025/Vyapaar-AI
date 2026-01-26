"""
API Gateway for MandiAI Assistant
Handles routing, authentication, rate limiting, and load balancing
"""

import os
from contextlib import asynccontextmanager
from typing import Dict, Any

import httpx
import structlog
from fastapi import FastAPI, HTTPException, Depends, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import redis.asyncio as redis

from .config import settings
from .middleware import RateLimitMiddleware, LoggingMiddleware
from .auth import verify_token
from .routes import health, voice, translation, price, negotiation, trust, analytics, financial, offline

logger = structlog.get_logger()

# Service URLs
SERVICE_URLS = {
    "voice-processing": os.getenv("VOICE_PROCESSING_URL", "http://voice-processing:8000"),
    "translation": os.getenv("TRANSLATION_URL", "http://translation:8000"),
    "price-discovery": os.getenv("PRICE_DISCOVERY_URL", "http://price-discovery:8000"),
    "negotiation": os.getenv("NEGOTIATION_URL", "http://negotiation:8000"),
    "trust-safety": os.getenv("TRUST_SAFETY_URL", "http://trust-safety:8000"),
    "analytics": os.getenv("ANALYTICS_URL", "http://analytics:8000"),
    "financial-inclusion": os.getenv("FINANCIAL_INCLUSION_URL", "http://financial-inclusion:8000"),
    "offline-mode": os.getenv("OFFLINE_MODE_URL", "http://offline-mode:8000"),
}

# Global HTTP client and Redis connection
http_client = None
redis_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global http_client, redis_client
    
    # Startup
    http_client = httpx.AsyncClient(timeout=30.0)
    redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    
    # Store in app state for access in routes
    app.state.http_client = http_client
    app.state.redis_client = redis_client
    app.state.service_urls = SERVICE_URLS
    
    logger.info("API Gateway started", service_urls=SERVICE_URLS)
    
    yield
    
    # Shutdown
    await http_client.aclose()
    await redis_client.close()
    logger.info("API Gateway stopped")


# Create FastAPI app
app = FastAPI(
    title="MandiAI API Gateway",
    description="API Gateway for MandiAI Voice-First AI Trade Assistant",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(RateLimitMiddleware)
app.add_middleware(LoggingMiddleware)

# Security
security = HTTPBearer(auto_error=False)


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Get current user from JWT token"""
    if not credentials:
        return None
    
    token_data = verify_token(credentials.credentials)
    if not token_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return token_data


# Include routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(voice.router, prefix="/api/v1/voice", tags=["voice"])
app.include_router(translation.router, prefix="/api/v1/translation", tags=["translation"])
app.include_router(price.router, prefix="/api/v1/price", tags=["price"])
app.include_router(negotiation.router, prefix="/api/v1/negotiation", tags=["negotiation"])
app.include_router(trust.router, prefix="/api/v1/trust", tags=["trust"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["analytics"])
app.include_router(financial.router, prefix="/api/v1/financial", tags=["financial"])
app.include_router(offline.router, prefix="/api/v1/offline", tags=["offline"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MandiAI API Gateway",
        "version": "1.0.0",
        "status": "operational",
        "services": list(SERVICE_URLS.keys())
    }


@app.get("/api/v1/status")
async def api_status():
    """API status endpoint"""
    return {
        "api_version": "v1",
        "gateway_status": "healthy",
        "services": SERVICE_URLS,
        "features": [
            "voice_processing",
            "translation",
            "price_discovery",
            "negotiation_assistance",
            "trust_safety",
            "analytics",
            "financial_inclusion",
            "offline_mode"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)