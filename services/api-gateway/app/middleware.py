"""
Custom middleware for API Gateway
"""

import time
from typing import Callable
import structlog
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import redis.asyncio as redis

logger = structlog.get_logger()


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for request/response logging"""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Log request
        logger.info(
            "request_started",
            method=request.method,
            url=str(request.url),
            client_ip=request.client.host if request.client else None
        )
        
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Log response
        logger.info(
            "request_completed",
            method=request.method,
            url=str(request.url),
            status_code=response.status_code,
            process_time=process_time
        )
        
        # Add processing time header
        response.headers["X-Process-Time"] = str(process_time)
        
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting"""
    
    def __init__(self, app, requests_per_minute: int = 100):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.window_size = 60  # 1 minute
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip rate limiting for health checks
        if request.url.path.startswith("/health"):
            return await call_next(request)
        
        client_ip = request.client.host if request.client else "unknown"
        
        # Get Redis client from app state
        redis_client = getattr(request.app.state, 'redis_client', None)
        
        if redis_client:
            try:
                # Create rate limit key
                key = f"rate_limit:{client_ip}"
                
                # Get current count
                current_count = await redis_client.get(key)
                
                if current_count is None:
                    # First request in window
                    await redis_client.setex(key, self.window_size, 1)
                elif int(current_count) >= self.requests_per_minute:
                    # Rate limit exceeded
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail="Rate limit exceeded. Please try again later."
                    )
                else:
                    # Increment counter
                    await redis_client.incr(key)
                    
            except Exception as e:
                # Log error but don't block request if Redis is unavailable
                logger.warning("rate_limit_error", error=str(e))
        
        return await call_next(request)