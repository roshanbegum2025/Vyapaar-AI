"""
Financial inclusion routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Dict, Any

logger = structlog.get_logger()
router = APIRouter()


class CreditAssessmentRequest(BaseModel):
    user_id: str
    trading_history: Dict[str, Any]


class PaymentPromotionRequest(BaseModel):
    user_id: str
    transaction_amount: float
    preferred_method: Optional[str] = None


@router.get("/credit-eligibility/{user_id}")
async def check_credit_eligibility(
    request: Request,
    user_id: str
):
    """Check micro-credit eligibility for a user"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["financial-inclusion"]
    
    try:
        response = await http_client.get(f"{service_url}/credit-eligibility/{user_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Financial inclusion service timeout")
    except Exception as e:
        logger.error("check_credit_eligibility_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/assess-credit")
async def assess_credit_score(request: Request, assessment_request: CreditAssessmentRequest):
    """Assess credit score based on trading patterns"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["financial-inclusion"]
    
    try:
        response = await http_client.post(
            f"{service_url}/assess-credit",
            json=assessment_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Financial inclusion service timeout")
    except Exception as e:
        logger.error("assess_credit_score_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/promote-digital-payment")
async def promote_digital_payment(request: Request, payment_request: PaymentPromotionRequest):
    """Promote digital payment adoption"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["financial-inclusion"]
    
    try:
        response = await http_client.post(
            f"{service_url}/promote-digital-payment",
            json=payment_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Financial inclusion service timeout")
    except Exception as e:
        logger.error("promote_digital_payment_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/government-schemes/{user_id}")
async def get_government_schemes(
    request: Request,
    user_id: str,
    state: Optional[str] = Query(None)
):
    """Get relevant government schemes for a user"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["financial-inclusion"]
    
    try:
        params = {"state": state} if state else {}
        response = await http_client.get(
            f"{service_url}/government-schemes/{user_id}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Financial inclusion service timeout")
    except Exception as e:
        logger.error("get_government_schemes_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/financial-products/{user_id}")
async def suggest_financial_products(
    request: Request,
    user_id: str
):
    """Suggest appropriate financial products"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["financial-inclusion"]
    
    try:
        response = await http_client.get(f"{service_url}/financial-products/{user_id}")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Financial inclusion service timeout")
    except Exception as e:
        logger.error("suggest_financial_products_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")