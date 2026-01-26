"""
Voice Processing Service for MandiAI Assistant
Handles speech-to-text, text-to-speech, and audio processing
"""

import os
import tempfile
from contextlib import asynccontextmanager
from typing import Optional

import structlog
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.responses import FileResponse
import redis.asyncio as redis

from .config import settings
from .models import TranscriptionResult, LanguageDetectionResult, AudioProcessingResult
from .services.speech_recognition import SpeechRecognitionService
from .services.text_to_speech import TextToSpeechService
from .services.audio_processing import AudioProcessingService
from .database import get_async_session

logger = structlog.get_logger()

# Global services
speech_recognition_service = None
text_to_speech_service = None
audio_processing_service = None
redis_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global speech_recognition_service, text_to_speech_service, audio_processing_service, redis_client
    
    # Startup
    speech_recognition_service = SpeechRecognitionService()
    text_to_speech_service = TextToSpeechService()
    audio_processing_service = AudioProcessingService()
    redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    
    # Store in app state
    app.state.speech_recognition = speech_recognition_service
    app.state.text_to_speech = text_to_speech_service
    app.state.audio_processing = audio_processing_service
    app.state.redis_client = redis_client
    
    logger.info("Voice Processing Service started")
    
    yield
    
    # Shutdown
    await redis_client.close()
    logger.info("Voice Processing Service stopped")


# Create FastAPI app
app = FastAPI(
    title="MandiAI Voice Processing Service",
    description="Speech-to-text, text-to-speech, and audio processing for MandiAI",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "voice-processing",
        "version": "1.0.0"
    }


@app.post("/speech-to-text", response_model=TranscriptionResult)
async def speech_to_text(
    audio_file: UploadFile = File(...),
    language: str = Form("hi"),
    user_id: Optional[str] = Form(None),
    db=Depends(get_async_session)
):
    """Convert speech to text"""
    try:
        # Validate audio file
        if not audio_file.content_type.startswith('audio/'):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            content = await audio_file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Process speech to text
            speech_service = app.state.speech_recognition
            result = await speech_service.transcribe_audio(temp_file_path, language)
            
            # Log the transcription for analytics
            if user_id:
                logger.info(
                    "speech_to_text_completed",
                    user_id=user_id,
                    language=language,
                    confidence=result.confidence,
                    text_length=len(result.text)
                )
            
            return result
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            
    except Exception as e:
        logger.error("speech_to_text_error", error=str(e))
        raise HTTPException(status_code=500, detail="Speech recognition failed")


@app.post("/text-to-speech")
async def text_to_speech(
    text: str = Form(...),
    language: str = Form("hi"),
    voice_profile: str = Form("default"),
    user_id: Optional[str] = Form(None)
):
    """Convert text to speech"""
    try:
        # Validate input
        if not text.strip():
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        if len(text) > 1000:
            raise HTTPException(status_code=400, detail="Text too long (max 1000 characters)")
        
        # Generate speech
        tts_service = app.state.text_to_speech
        audio_file_path = await tts_service.synthesize_speech(text, language, voice_profile)
        
        # Log the synthesis for analytics
        if user_id:
            logger.info(
                "text_to_speech_completed",
                user_id=user_id,
                language=language,
                voice_profile=voice_profile,
                text_length=len(text)
            )
        
        # Return audio file
        return FileResponse(
            audio_file_path,
            media_type="audio/wav",
            filename="speech.wav",
            background=lambda: os.unlink(audio_file_path)  # Clean up after sending
        )
        
    except Exception as e:
        logger.error("text_to_speech_error", error=str(e))
        raise HTTPException(status_code=500, detail="Speech synthesis failed")


@app.post("/detect-language", response_model=LanguageDetectionResult)
async def detect_language(
    audio_file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """Detect language from audio"""
    try:
        # Validate audio file
        if not audio_file.content_type.startswith('audio/'):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            content = await audio_file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Detect language
            speech_service = app.state.speech_recognition
            result = await speech_service.detect_language(temp_file_path)
            
            # Log the detection for analytics
            if user_id:
                logger.info(
                    "language_detection_completed",
                    user_id=user_id,
                    detected_language=result.language,
                    confidence=result.confidence
                )
            
            return result
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
            
    except Exception as e:
        logger.error("detect_language_error", error=str(e))
        raise HTTPException(status_code=500, detail="Language detection failed")


@app.post("/enhance-audio")
async def enhance_audio(
    audio_file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """Enhance audio quality"""
    try:
        # Validate audio file
        if not audio_file.content_type.startswith('audio/'):
            raise HTTPException(status_code=400, detail="Invalid audio file format")
        
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_file:
            content = await audio_file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Enhance audio
            audio_service = app.state.audio_processing
            enhanced_file_path = await audio_service.enhance_audio(temp_file_path)
            
            # Log the enhancement for analytics
            if user_id:
                logger.info(
                    "audio_enhancement_completed",
                    user_id=user_id
                )
            
            # Return enhanced audio file
            return FileResponse(
                enhanced_file_path,
                media_type="audio/wav",
                filename="enhanced_audio.wav",
                background=lambda: [os.unlink(temp_file_path), os.unlink(enhanced_file_path)]
            )
            
        except Exception:
            # Clean up temporary file on error
            os.unlink(temp_file_path)
            raise
            
    except Exception as e:
        logger.error("enhance_audio_error", error=str(e))
        raise HTTPException(status_code=500, detail="Audio enhancement failed")


@app.get("/supported-languages")
async def get_supported_languages():
    """Get list of supported languages"""
    return {
        "languages": settings.supported_languages,
        "default_language": "hi"
    }


@app.get("/voice-profiles")
async def get_voice_profiles():
    """Get available voice profiles"""
    return {
        "profiles": ["default", "male", "female", "child"],
        "default_profile": "default"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)