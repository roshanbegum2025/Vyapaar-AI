"""
Data models for Voice Processing Service
"""

from datetime import datetime
from decimal import Decimal
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field, validator


class TranscriptionResult(BaseModel):
    """Result of speech-to-text conversion"""
    text: str
    confidence: Decimal
    detected_language: str
    alternative_transcriptions: List[str] = Field(default_factory=list)
    processing_time: float
    audio_duration: float
    
    @validator('confidence')
    def validate_confidence(cls, v):
        if not (0 <= v <= 1):
            raise ValueError('Confidence must be between 0 and 1')
        return v
    
    @validator('processing_time', 'audio_duration')
    def validate_positive_time(cls, v):
        if v < 0:
            raise ValueError('Time values must be positive')
        return v


class LanguageDetectionResult(BaseModel):
    """Result of language detection from audio"""
    language: str
    confidence: Decimal
    alternative_languages: List[Tuple[str, Decimal]] = Field(default_factory=list)
    processing_time: float
    
    @validator('confidence')
    def validate_confidence(cls, v):
        if not (0 <= v <= 1):
            raise ValueError('Confidence must be between 0 and 1')
        return v


class AudioProcessingResult(BaseModel):
    """Result of audio processing/enhancement"""
    success: bool
    message: str
    processing_time: float
    audio_quality_score: Optional[Decimal] = None
    enhancement_applied: List[str] = Field(default_factory=list)
    
    @validator('audio_quality_score')
    def validate_quality_score(cls, v):
        if v is not None and not (0 <= v <= 1):
            raise ValueError('Quality score must be between 0 and 1')
        return v


class VoiceProfile(BaseModel):
    """Voice profile configuration"""
    profile_id: str
    name: str
    language: str
    gender: str
    age_group: str
    description: str
    is_active: bool = True
    
    @validator('gender')
    def validate_gender(cls, v):
        allowed_genders = ['male', 'female', 'neutral']
        if v.lower() not in allowed_genders:
            raise ValueError(f'Gender must be one of: {allowed_genders}')
        return v.lower()
    
    @validator('age_group')
    def validate_age_group(cls, v):
        allowed_ages = ['child', 'adult', 'elderly']
        if v.lower() not in allowed_ages:
            raise ValueError(f'Age group must be one of: {allowed_ages}')
        return v.lower()


class SpeechRecognitionRequest(BaseModel):
    """Request for speech recognition"""
    audio_data: bytes
    language: str = "hi"
    user_id: Optional[str] = None
    enhance_audio: bool = True
    confidence_threshold: Optional[float] = None
    
    @validator('language')
    def validate_language(cls, v):
        supported_languages = ["hi", "en", "ta", "te", "bn", "mr", "gu", "kn", "ml", "pa"]
        if v not in supported_languages:
            raise ValueError(f'Language must be one of: {supported_languages}')
        return v


class TextToSpeechRequest(BaseModel):
    """Request for text-to-speech synthesis"""
    text: str
    language: str = "hi"
    voice_profile: str = "default"
    speed: float = 1.0
    volume: float = 0.9
    user_id: Optional[str] = None
    
    @validator('text')
    def validate_text(cls, v):
        if not v.strip():
            raise ValueError('Text cannot be empty')
        if len(v) > 1000:
            raise ValueError('Text too long (max 1000 characters)')
        return v.strip()
    
    @validator('speed')
    def validate_speed(cls, v):
        if not (0.5 <= v <= 2.0):
            raise ValueError('Speed must be between 0.5 and 2.0')
        return v
    
    @validator('volume')
    def validate_volume(cls, v):
        if not (0.0 <= v <= 1.0):
            raise ValueError('Volume must be between 0.0 and 1.0')
        return v


class AudioMetrics(BaseModel):
    """Audio quality metrics"""
    duration: float
    sample_rate: int
    channels: int
    bit_depth: int
    noise_level: Decimal
    clarity_score: Decimal
    volume_level: Decimal
    signal_to_noise_ratio: Optional[float] = None
    
    @validator('duration')
    def validate_duration(cls, v):
        if v <= 0:
            raise ValueError('Duration must be positive')
        return v
    
    @validator('sample_rate')
    def validate_sample_rate(cls, v):
        if v < 8000 or v > 48000:
            raise ValueError('Sample rate must be between 8000 and 48000 Hz')
        return v
    
    @validator('noise_level', 'clarity_score', 'volume_level')
    def validate_score_range(cls, v):
        if not (0 <= v <= 1):
            raise ValueError('Score must be between 0 and 1')
        return v


class VoiceProcessingLog(BaseModel):
    """Log entry for voice processing operations"""
    id: UUID
    user_id: Optional[str]
    operation_type: str  # "speech_to_text", "text_to_speech", "language_detection", "audio_enhancement"
    language: str
    success: bool
    processing_time: float
    confidence: Optional[Decimal]
    error_message: Optional[str]
    audio_duration: Optional[float] = None
    text_length: Optional[int] = None
    created_at: datetime
    
    @validator('operation_type')
    def validate_operation_type(cls, v):
        allowed_types = ["speech_to_text", "text_to_speech", "language_detection", "audio_enhancement"]
        if v not in allowed_types:
            raise ValueError(f'Operation type must be one of: {allowed_types}')
        return v


class LanguageSupport(BaseModel):
    """Language support information"""
    language_code: str
    language_name: str
    native_name: str
    speech_recognition_supported: bool
    text_to_speech_supported: bool
    quality_score: Decimal
    regional_dialects: List[str] = Field(default_factory=list)
    is_active: bool = True
    
    @validator('quality_score')
    def validate_quality_score(cls, v):
        if not (0 <= v <= 1):
            raise ValueError('Quality score must be between 0 and 1')
        return v


class VoiceProcessingStats(BaseModel):
    """Statistics for voice processing operations"""
    total_requests: int
    successful_requests: int
    failed_requests: int
    average_processing_time: float
    average_confidence: Decimal
    language_distribution: Dict[str, int]
    operation_distribution: Dict[str, int]
    
    @property
    def success_rate(self) -> float:
        if self.total_requests == 0:
            return 0.0
        return self.successful_requests / self.total_requests


class FallbackOptions(BaseModel):
    """Fallback options when voice processing fails"""
    text_input_available: bool = True
    alternative_languages: List[str] = Field(default_factory=list)
    suggested_actions: List[str] = Field(default_factory=list)
    error_context: Optional[str] = None


class VoiceProcessingResponse(BaseModel):
    """Generic response wrapper for voice processing operations"""
    success: bool
    data: Optional[Any] = None
    error: Optional[str] = None
    fallback_options: Optional[FallbackOptions] = None
    processing_time: float
    request_id: Optional[str] = None