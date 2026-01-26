"""
Trust and safety routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

logger = structlog.get_logger()
router = APIRouter()


class TrustScoreRequest(BaseModel):
    user_id: str


class FraudDetectionRequest(BaseModel):
    transaction_data: Dict[str, Any]
    user_behavior: Dict[str, Any]
    user_id: str


class BiasCheckRequest(BaseModel):
    recommendation: Dict[str, Any]
    user_demographics: Dict[str, Any]
    user_id: str


class SuspiciousActivityRequest(BaseModel):
    activity_data: Dict[str, Any]
    user_id: str


@router.get("/score/{user_id}")
async def get_trust_score(request: Request, user_id: str):
    """Get trust score for a user"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["trust-safety"]
    
    try:
        response = await http_client.get(f"{service_url}/score/{user_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Trust and safety service timeout")
    except Exception as e:
        logger.error("get_trust_score_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/detect-fraud")
async def detect_fraud(request: Request, fraud_request: FraudDetectionRequest):
    """Detect potential fraud in transaction"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["trust-safety"]
    
    try:
        response = await http_client.post(
            f"{service_url}/detect-fraud",
            json=fraud_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Trust and safety service timeout")
    except Exception as e:
        logger.error("detect_fraud_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/check-bias")
async def check_bias(request: Request, bias_request: BiasCheckRequest):
    """Check for bias in recommendations"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["trust-safety"]
    
    try:
        response = await http_client.post(
            f"{service_url}/check-bias",
            json=bias_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Trust and safety service timeout")
    except Exception as e:
        logger.error("check_bias_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/report-suspicious")
async def report_suspicious_activity(request: Request, activity_request: SuspiciousActivityRequest):
    """Report suspicious activity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["trust-safety"]
    
    try:
        response = await http_client.post(
            f"{service_url}/report-suspicious",
            json=activity_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Trust and safety service timeout")
    except Exception as e:
        logger.error("report_suspicious_activity_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/update-score/{user_id}")
async def update_trust_score(
    request: Request,
    user_id: str,
    transaction_outcome: str,
    transaction_value: float
):
    """Update trust score based on transaction outcome"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["trust-safety"]
    
    try:
        data = {
            "transaction_outcome": transaction_outcome,
            "transaction_value": transaction_value
        }
        
        response = await http_client.put(
            f"{service_url}/update-score/{user_id}",
            json=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Trust and safety service timeout")
    except Exception as e:
        logger.error("update_trust_score_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")