"""
Translation routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel
from typing import Optional

logger = structlog.get_logger()
router = APIRouter()


class TranslationRequest(BaseModel):
    text: str
    source_language: str
    target_language: str
    user_id: Optional[str] = None


class LanguageDetectionRequest(BaseModel):
    text: str
    user_id: Optional[str] = None


class TerminologyRequest(BaseModel):
    commodity: str
    language: str
    user_id: Optional[str] = None


@router.post("/translate")
async def translate_text(request: Request, translation_request: TranslationRequest):
    """Translate text between languages"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["translation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/translate",
            json=translation_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Translation service timeout")
    except Exception as e:
        logger.error("translate_text_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/detect-language")
async def detect_text_language(request: Request, detection_request: LanguageDetectionRequest):
    """Detect language from text"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["translation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/detect-language",
            json=detection_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Translation service timeout")
    except Exception as e:
        logger.error("detect_text_language_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/agricultural-terms")
async def get_agricultural_terms(request: Request, terminology_request: TerminologyRequest):
    """Get agricultural terminology for a commodity"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["translation"]
    
    try:
        response = await http_client.post(
            f"{service_url}/agricultural-terms",
            json=terminology_request.dict()
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Translation service timeout")
    except Exception as e:
        logger.error("get_agricultural_terms_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/supported-languages")
async def get_supported_languages(request: Request):
    """Get list of supported languages"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["translation"]
    
    try:
        response = await http_client.get(f"{service_url}/supported-languages")
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Translation service timeout")
    except Exception as e:
        logger.error("get_supported_languages_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")