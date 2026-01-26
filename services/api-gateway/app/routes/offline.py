"""
Offline mode routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

logger = structlog.get_logger()
router = APIRouter()


class SyncRequest(BaseModel):
    user_id: str
    offline_data: Dict[str, Any]
    last_sync_timestamp: Optional[str] = None


class CacheRequest(BaseModel):
    user_id: str
    data_types: List[str]  # e.g., ["prices", "commodities", "markets"]
    location: Dict[str, str]  # state, district, market


@router.post("/sync")
async def sync_offline_data(request: Request, sync_request: SyncRequest):
    """Sync offline data when connectivity returns"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["offline-mode"]
    
    try:
        response = await http_client.post(
            f"{service_url}/sync",
            json=sync_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Offline mode service timeout")
    except Exception as e:
        logger.error("sync_offline_data_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/cache")
async def prepare_offline_cache(request: Request, cache_request: CacheRequest):
    """Prepare offline cache for a user"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["offline-mode"]
    
    try:
        response = await http_client.post(
            f"{service_url}/cache",
            json=cache_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Offline mode service timeout")
    except Exception as e:
        logger.error("prepare_offline_cache_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/cached-prices/{user_id}")
async def get_cached_prices(
    request: Request,
    user_id: str,
    commodity: Optional[str] = None
):
    """Get cached price estimates for offline use"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["offline-mode"]
    
    try:
        params = {"commodity": commodity} if commodity else {}
        response = await http_client.get(
            f"{service_url}/cached-prices/{user_id}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Offline mode service timeout")
    except Exception as e:
        logger.error("get_cached_prices_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/connectivity-status/{user_id}")
async def get_connectivity_status(
    request: Request,
    user_id: str
):
    """Get connectivity status and available features"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["offline-mode"]
    
    try:
        response = await http_client.get(f"{service_url}/connectivity-status/{user_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Offline mode service timeout")
    except Exception as e:
        logger.error("get_connectivity_status_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/sms-integration")
async def handle_sms_integration(
    request: Request,
    phone_number: str,
    message: str,
    user_id: Optional[str] = None
):
    """Handle SMS integration for basic functionality"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["offline-mode"]
    
    try:
        data = {
            "phone_number": phone_number,
            "message": message,
            "user_id": user_id
        }
        
        response = await http_client.post(
            f"{service_url}/sms-integration",
            json=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Offline mode service timeout")
    except Exception as e:
        logger.error("handle_sms_integration_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")