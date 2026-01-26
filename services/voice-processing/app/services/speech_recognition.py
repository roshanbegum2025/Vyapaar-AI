"""
Speech Recognition Service for MandiAI
Handles speech-to-text conversion and language detection
"""

import asyncio
import time
from decimal import Decimal
from typing import List, Tuple

import speech_recognition as sr
import librosa
import numpy as np
import structlog

from ..models import TranscriptionResult, LanguageDetectionResult
from ..config import settings

logger = structlog.get_logger()


class SpeechRecognitionService:
    """Service for speech recognition and language detection"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        self.recognizer.operation_timeout = settings.speech_timeout
        
        # Language mapping for speech recognition
        self.language_mapping = {
            "hi": "hi-IN",
            "en": "en-IN",
            "ta": "ta-IN",
            "te": "te-IN",
            "bn": "bn-IN",
            "mr": "mr-IN",
            "gu": "gu-IN",
            "kn": "kn-IN",
            "ml": "ml-IN",
            "pa": "pa-IN"
        }
    
    async def transcribe_audio(self, audio_file_path: str, language: str = "hi") -> TranscriptionResult:
        """Transcribe audio file to text"""
        start_time = time.time()
        
        try:
            # Load audio file
            with sr.AudioFile(audio_file_path) as source:
                # Get audio duration
                audio_data, sample_rate = librosa.load(audio_file_path, sr=None)
                audio_duration = len(audio_data) / sample_rate
                
                # Adjust for ambient noise
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Record audio
                audio = self.recognizer.record(source)
            
            # Get language code for recognition
            recognition_language = self.language_mapping.get(language, "hi-IN")
            
            # Perform speech recognition
            try:
                # Primary recognition attempt
                text = await asyncio.to_thread(
                    self.recognizer.recognize_google,
                    audio,
                    language=recognition_language,
                    show_all=False
                )
                
                confidence = Decimal("0.85")  # Default confidence for successful recognition
                alternative_transcriptions = []
                
                # Try to get alternative transcriptions
                try:
                    alternatives = await asyncio.to_thread(
                        self.recognizer.recognize_google,
                        audio,
                        language=recognition_language,
                        show_all=True
                    )
                    
                    if isinstance(alternatives, dict) and 'alternative' in alternatives:
                        for alt in alternatives['alternative'][:3]:  # Top 3 alternatives
                            if 'transcript' in alt and alt['transcript'] != text:
                                alternative_transcriptions.append(alt['transcript'])
                            if 'confidence' in alt:
                                confidence = Decimal(str(alt['confidence']))
                
                except Exception as e:
                    logger.warning("failed_to_get_alternatives", error=str(e))
                
            except sr.UnknownValueError:
                # Try with different language if primary fails
                if language != "en":
                    try:
                        text = await asyncio.to_thread(
                            self.recognizer.recognize_google,
                            audio,
                            language="en-IN"
                        )
                        confidence = Decimal("0.70")  # Lower confidence for fallback
                        language = "en"  # Update detected language
                        alternative_transcriptions = []
                    except:
                        raise sr.UnknownValueError("Could not understand audio")
                else:
                    raise sr.UnknownValueError("Could not understand audio")
            
            except sr.RequestError as e:
                logger.error("speech_recognition_api_error", error=str(e))
                raise Exception(f"Speech recognition service error: {e}")
            
            processing_time = time.time() - start_time
            
            # Validate confidence threshold
            if confidence < Decimal(str(settings.speech_confidence_threshold)):
                logger.warning(
                    "low_confidence_transcription",
                    confidence=confidence,
                    threshold=settings.speech_confidence_threshold
                )
            
            return TranscriptionResult(
                text=text.strip(),
                confidence=confidence,
                detected_language=language,
                alternative_transcriptions=alternative_transcriptions,
                processing_time=processing_time,
                audio_duration=audio_duration
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error("transcription_failed", error=str(e), processing_time=processing_time)
            raise Exception(f"Transcription failed: {str(e)}")
    
    async def detect_language(self, audio_file_path: str) -> LanguageDetectionResult:
        """Detect language from audio file"""
        start_time = time.time()
        
        try:
            # Load audio file
            with sr.AudioFile(audio_file_path) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.record(source)
            
            # Try recognition with different languages to detect the most likely one
            language_scores = []
            
            for lang_code, recognition_lang in self.language_mapping.items():
                try:
                    # Attempt recognition with this language
                    result = await asyncio.to_thread(
                        self.recognizer.recognize_google,
                        audio,
                        language=recognition_lang,
                        show_all=True
                    )
                    
                    if isinstance(result, dict) and 'alternative' in result:
                        # Get confidence from the best alternative
                        best_alternative = result['alternative'][0]
                        confidence = best_alternative.get('confidence', 0.0)
                        language_scores.append((lang_code, Decimal(str(confidence))))
                    else:
                        # Simple string result, assign moderate confidence
                        language_scores.append((lang_code, Decimal("0.75")))
                        
                except (sr.UnknownValueError, sr.RequestError):
                    # Language not recognized, assign low confidence
                    language_scores.append((lang_code, Decimal("0.0")))
            
            # Sort by confidence and get the best match
            language_scores.sort(key=lambda x: x[1], reverse=True)
            
            if not language_scores or language_scores[0][1] == Decimal("0.0"):
                # No language detected, default to Hindi
                detected_language = "hi"
                confidence = Decimal("0.5")
                alternatives = []
            else:
                detected_language = language_scores[0][0]
                confidence = language_scores[0][1]
                alternatives = [(lang, conf) for lang, conf in language_scores[1:4] if conf > Decimal("0.1")]
            
            processing_time = time.time() - start_time
            
            return LanguageDetectionResult(
                language=detected_language,
                confidence=confidence,
                alternative_languages=alternatives,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error("language_detection_failed", error=str(e), processing_time=processing_time)
            raise Exception(f"Language detection failed: {str(e)}")
    
    def _analyze_audio_features(self, audio_file_path: str) -> dict:
        """Analyze audio features for quality assessment"""
        try:
            # Load audio
            y, sr = librosa.load(audio_file_path, sr=settings.audio_sample_rate)
            
            # Calculate features
            features = {
                "duration": len(y) / sr,
                "sample_rate": sr,
                "rms_energy": float(np.sqrt(np.mean(y**2))),
                "zero_crossing_rate": float(np.mean(librosa.feature.zero_crossing_rate(y))),
                "spectral_centroid": float(np.mean(librosa.feature.spectral_centroid(y=y, sr=sr))),
                "spectral_rolloff": float(np.mean(librosa.feature.spectral_rolloff(y=y, sr=sr))),
            }
            
            return features
            
        except Exception as e:
            logger.warning("audio_feature_analysis_failed", error=str(e))
            return {}