"""
Price discovery routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

logger = structlog.get_logger()
router = APIRouter()


class PriceQueryRequest(BaseModel):
    commodity: str
    market: str
    user_id: Optional[str] = None


class FairPriceRequest(BaseModel):
    commodity: str
    quality: str
    quantity: float
    unit: str = "quintal"
    user_id: Optional[str] = None


@router.get("/current/{commodity}/{market}")
async def get_current_price(
    request: Request,
    commodity: str,
    market: str,
    user_id: Optional[str] = Query(None)
):
    """Get current price for a commodity in a specific market"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/current/{commodity}/{market}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_current_price_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/history/{commodity}/{market}")
async def get_price_history(
    request: Request,
    commodity: str,
    market: str,
    days: int = Query(30, ge=1, le=365),
    user_id: Optional[str] = Query(None)
):
    """Get price history for a commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        params = {"days": days}
        if user_id:
            params["user_id"] = user_id
            
        response = await http_client.get(
            f"{service_url}/history/{commodity}/{market}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_price_history_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/fair-price")
async def get_fair_price_range(request: Request, fair_price_request: FairPriceRequest):
    """Get fair price range for a commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        response = await http_client.post(
            f"{service_url}/fair-price",
            json=fair_price_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_fair_price_range_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/trends/{commodity}/{region}")
async def get_market_trends(
    request: Request,
    commodity: str,
    region: str,
    user_id: Optional[str] = Query(None)
):
    """Get market trends for a commodity in a region"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/trends/{commodity}/{region}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_market_trends_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/supply-demand/{commodity}")
async def get_supply_demand_signals(
    request: Request,
    commodity: str,
    user_id: Optional[str] = Query(None)
):
    """Get supply-demand signals for a commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/supply-demand/{commodity}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_supply_demand_signals_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/commodities")
async def get_supported_commodities(request: Request):
    """Get list of supported commodities"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        response = await http_client.get(f"{service_url}/commodities")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_supported_commodities_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/markets")
async def get_supported_markets(request: Request):
    """Get list of supported markets"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["price-discovery"]
    
    try:
        response = await http_client.get(f"{service_url}/markets")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Price discovery service timeout")
    except Exception as e:
        logger.error("get_supported_markets_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")