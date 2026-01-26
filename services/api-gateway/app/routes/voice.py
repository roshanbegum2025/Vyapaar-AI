"""
Voice processing routes for API Gateway
"""

import httpx
import structlog
from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Form
from typing import Optional

logger = structlog.get_logger()
router = APIRouter()


@router.post("/speech-to-text")
async def speech_to_text(
    request: Request,
    audio_file: UploadFile = File(...),
    language: str = Form("hi"),
    user_id: Optional[str] = Form(None)
):
    """Convert speech to text"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["voice-processing"]
    
    try:
        # Forward request to voice processing service
        files = {"audio_file": (audio_file.filename, await audio_file.read(), audio_file.content_type)}
        data = {"language": language}
        if user_id:
            data["user_id"] = user_id
        
        response = await http_client.post(
            f"{service_url}/speech-to-text",
            files=files,
            data=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Voice processing service timeout")
    except Exception as e:
        logger.error("speech_to_text_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/text-to-speech")
async def text_to_speech(
    request: Request,
    text: str = Form(...),
    language: str = Form("hi"),
    voice_profile: Optional[str] = Form("default"),
    user_id: Optional[str] = Form(None)
):
    """Convert text to speech"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["voice-processing"]
    
    try:
        data = {
            "text": text,
            "language": language,
            "voice_profile": voice_profile or "default"
        }
        if user_id:
            data["user_id"] = user_id
        
        response = await http_client.post(
            f"{service_url}/text-to-speech",
            data=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Voice processing service timeout")
    except Exception as e:
        logger.error("text_to_speech_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/detect-language")
async def detect_language(
    request: Request,
    audio_file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """Detect language from audio"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["voice-processing"]
    
    try:
        files = {"audio_file": (audio_file.filename, await audio_file.read(), audio_file.content_type)}
        data = {}
        if user_id:
            data["user_id"] = user_id
        
        response = await http_client.post(
            f"{service_url}/detect-language",
            files=files,
            data=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Voice processing service timeout")
    except Exception as e:
        logger.error("detect_language_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/enhance-audio")
async def enhance_audio(
    request: Request,
    audio_file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """Enhance audio quality"""
    http_client = request.app.state.http_client
    service_url = request.app.state.service_urls["voice-processing"]
    
    try:
        files = {"audio_file": (audio_file.filename, await audio_file.read(), audio_file.content_type)}
        data = {}
        if user_id:
            data["user_id"] = user_id
        
        response = await http_client.post(
            f"{service_url}/enhance-audio",
            files=files,
            data=data
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            raise HTTPException(status_code=response.status_code, detail=response.text)
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Voice processing service timeout")
    except Exception as e:
        logger.error("enhance_audio_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")