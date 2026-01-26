"""
Health check routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException
from typing import Dict, Any

logger = structlog.get_logger()
router = APIRouter()


@router.get("/")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "api-gateway",
        "version": "1.0.0"
    }


@router.get("/detailed")
async def detailed_health_check(request: Request):
    """Detailed health check including all services"""
    http_client = request.app.state.http_client
    service_urls = request.app.state.service_urls
    redis_client = request.app.state.redis_client
    
    health_status = {
        "gateway": "healthy",
        "services": {},
        "redis": "unknown"
    }
    
    # Check Redis
    try:
        await redis_client.ping()
        health_status["redis"] = "healthy"
    except Exception as e:
        health_status["redis"] = f"unhealthy: {str(e)}"
    
    # Check each service
    for service_name, service_url in service_urls.items():
        try:
            response = await http_client.get(f"{service_url}/health", timeout=5.0)
            if response.status_code == 200:
                health_status["services"][service_name] = "healthy"
            else:
                health_status["services"][service_name] = f"unhealthy: HTTP {response.status_code}"
        except httpx.TimeoutException:
            health_status["services"][service_name] = "unhealthy: timeout"
        except Exception as e:
            health_status["services"][service_name] = f"unhealthy: {str(e)}"
    
    # Determine overall status
    unhealthy_services = [name for name, status in health_status["services"].items() if not status.startswith("healthy")]
    
    if unhealthy_services:
        health_status["overall"] = "degraded"
        health_status["unhealthy_services"] = unhealthy_services
    else:
        health_status["overall"] = "healthy"
    
    return health_status


@router.get("/ready")
async def readiness_check(request: Request):
    """Readiness check for Kubernetes"""
    try:
        redis_client = request.app.state.redis_client
        await redis_client.ping()
        return {"status": "ready"}
    except Exception as e:
        logger.error("readiness_check_failed", error=str(e))
        raise HTTPException(status_code=503, detail="Service not ready")


@router.get("/live")
async def liveness_check():
    """Liveness check for Kubernetes"""
    return {"status": "alive"}