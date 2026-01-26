"""
Analytics routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException, Query
from typing import Optional

logger = structlog.get_logger()
router = APIRouter()


@router.get("/heatmap/{region}/{commodity}")
async def generate_market_heatmap(
    request: Request,
    region: str,
    commodity: str,
    user_id: Optional[str] = Query(None)
):
    """Generate market heatmap for a region and commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["analytics"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/heatmap/{region}/{commodity}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Analytics service timeout")
    except Exception as e:
        logger.error("generate_market_heatmap_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/forecast/{commodity}")
async def forecast_demand(
    request: Request,
    commodity: str,
    timeframe: int = Query(30, ge=1, le=365),
    user_id: Optional[str] = Query(None)
):
    """Forecast demand for a commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["analytics"]
    
    try:
        params = {"timeframe": timeframe}
        if user_id:
            params["user_id"] = user_id
            
        response = await http_client.get(
            f"{service_url}/forecast/{commodity}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Analytics service timeout")
    except Exception as e:
        logger.error("forecast_demand_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/crop-alerts/{region}")
async def get_crop_alerts(
    request: Request,
    region: str,
    user_id: Optional[str] = Query(None)
):
    """Get crop alerts for a region"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["analytics"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/crop-alerts/{region}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Analytics service timeout")
    except Exception as e:
        logger.error("get_crop_alerts_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/dashboard/{institution_id}")
async def get_institutional_dashboard(
    request: Request,
    institution_id: str,
    user_id: Optional[str] = Query(None)
):
    """Get institutional dashboard data"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["analytics"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/dashboard/{institution_id}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Analytics service timeout")
    except Exception as e:
        logger.error("get_institutional_dashboard_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/market-efficiency/{market}")
async def analyze_market_efficiency(
    request: Request,
    market: str,
    timeframe: int = Query(30, ge=1, le=365),
    user_id: Optional[str] = Query(None)
):
    """Analyze market efficiency metrics"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["analytics"]
    
    try:
        params = {"timeframe": timeframe}
        if user_id:
            params["user_id"] = user_id
            
        response = await http_client.get(
            f"{service_url}/market-efficiency/{market}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Analytics service timeout")
    except Exception as e:
        logger.error("analyze_market_efficiency_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")