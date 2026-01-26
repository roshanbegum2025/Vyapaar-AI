"""
Negotiation assistance routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

logger = structlog.get_logger()
router = APIRouter()


class NegotiationRequest(BaseModel):
    current_offer: float
    commodity: str
    market: str
    quantity: float
    quality: str
    user_id: str
    counterpart_id: Optional[str] = None


class EmotionAnalysisRequest(BaseModel):
    text: str
    audio_data: Optional[str] = None  # Base64 encoded audio
    user_id: str


class AcceptancePredictionRequest(BaseModel):
    offer: float
    negotiation_history: List[Dict[str, Any]]
    user_id: str


@router.post("/suggest-counter-offer")
async def suggest_counter_offer(request: Request, negotiation_request: NegotiationRequest):
    """Get AI-powered counter-offer suggestion"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["negotiation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/suggest-counter-offer",
            json=negotiation_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Negotiation service timeout")
    except Exception as e:
        logger.error("suggest_counter_offer_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/analyze-emotion")
async def analyze_emotional_tone(request: Request, emotion_request: EmotionAnalysisRequest):
    """Analyze emotional tone from text and/or audio"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["negotiation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/analyze-emotion",
            json=emotion_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Negotiation service timeout")
    except Exception as e:
        logger.error("analyze_emotional_tone_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/predict-acceptance")
async def predict_acceptance_probability(request: Request, prediction_request: AcceptancePredictionRequest):
    """Predict acceptance probability for an offer"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["negotiation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/predict-acceptance",
            json=prediction_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Negotiation service timeout")
    except Exception as e:
        logger.error("predict_acceptance_probability_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/cultural-guidance/{region}")
async def get_cultural_guidance(
    request: Request,
    region: str,
    user_id: Optional[str] = None
):
    """Get cultural negotiation guidance for a region"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["negotiation"]
    
    try:
        params = {"user_id": user_id} if user_id else {}
        response = await http_client.get(
            f"{service_url}/cultural-guidance/{region}",
            params=params
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Negotiation service timeout")
    except Exception as e:
        logger.error("get_cultural_guidance_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")