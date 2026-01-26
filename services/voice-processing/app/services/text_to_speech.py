"""
Text-to-Speech Service for MandiAI
Handles text-to-speech synthesis in multiple Indian languages
"""

import asyncio
import os
import tempfile
import time
from typing import Optional

import pyttsx3
import structlog

from ..config import settings

logger = structlog.get_logger()


class TextToSpeechService:
    """Service for text-to-speech synthesis"""
    
    def __init__(self):
        self.engine = None
        self._initialize_engine()
        
        # Voice profile mapping
        self.voice_profiles = {
            "default": {"rate": 150, "volume": 0.9},
            "male": {"rate": 140, "volume": 0.9},
            "female": {"rate": 160, "volume": 0.9},
            "child": {"rate": 180, "volume": 0.8},
            "slow": {"rate": 120, "volume": 0.9},
            "fast": {"rate": 200, "volume": 0.9}
        }
        
        # Language-specific settings
        self.language_settings = {
            "hi": {"rate_multiplier": 1.0, "pitch_adjustment": 0},
            "en": {"rate_multiplier": 1.1, "pitch_adjustment": 0},
            "ta": {"rate_multiplier": 0.9, "pitch_adjustment": 5},
            "te": {"rate_multiplier": 0.9, "pitch_adjustment": 3},
            "bn": {"rate_multiplier": 0.95, "pitch_adjustment": 2},
            "mr": {"rate_multiplier": 1.0, "pitch_adjustment": 0},
            "gu": {"rate_multiplier": 1.0, "pitch_adjustment": 1},
            "kn": {"rate_multiplier": 0.9, "pitch_adjustment": 4},
            "ml": {"rate_multiplier": 0.85, "pitch_adjustment": 6},
            "pa": {"rate_multiplier": 1.05, "pitch_adjustment": -1}
        }
    
    def _initialize_engine(self):
        """Initialize the TTS engine"""
        try:
            self.engine = pyttsx3.init()
            
            # Set default properties
            self.engine.setProperty('rate', 150)
            self.engine.setProperty('volume', 0.9)
            
            # Get available voices
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer Indian English voice if available
                for voice in voices:
                    if 'indian' in voice.name.lower() or 'hindi' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
                else:
                    # Use first available voice
                    self.engine.setProperty('voice', voices[0].id)
            
            logger.info("TTS engine initialized successfully")
            
        except Exception as e:
            logger.error("tts_engine_initialization_failed", error=str(e))
            self.engine = None
    
    async def synthesize_speech(
        self,
        text: str,
        language: str = "hi",
        voice_profile: str = "default",
        speed: float = 1.0,
        volume: float = 0.9
    ) -> str:
        """Synthesize speech from text and return audio file path"""
        
        if not self.engine:
            raise Exception("TTS engine not available")
        
        try:
            # Create temporary file for output
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
            output_path = temp_file.name
            temp_file.close()
            
            # Configure voice settings
            await self._configure_voice(language, voice_profile, speed, volume)
            
            # Preprocess text for better pronunciation
            processed_text = self._preprocess_text(text, language)
            
            # Synthesize speech
            await asyncio.to_thread(self._synthesize_to_file, processed_text, output_path)
            
            # Verify output file was created
            if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
                raise Exception("Failed to generate audio file")
            
            logger.info(
                "speech_synthesis_completed",
                language=language,
                voice_profile=voice_profile,
                text_length=len(text),
                output_file=output_path
            )
            
            return output_path
            
        except Exception as e:
            logger.error("speech_synthesis_failed", error=str(e))
            # Clean up on error
            if 'output_path' in locals() and os.path.exists(output_path):
                os.unlink(output_path)
            raise Exception(f"Speech synthesis failed: {str(e)}")
    
    def _synthesize_to_file(self, text: str, output_path: str):
        """Synthesize speech to file (synchronous)"""
        try:
            self.engine.save_to_file(text, output_path)
            self.engine.runAndWait()
        except Exception as e:
            logger.error("synthesis_to_file_failed", error=str(e))
            raise
    
    async def _configure_voice(
        self,
        language: str,
        voice_profile: str,
        speed: float,
        volume: float
    ):
        """Configure voice settings based on language and profile"""
        try:
            # Get base settings for voice profile
            profile_settings = self.voice_profiles.get(voice_profile, self.voice_profiles["default"])
            
            # Get language-specific adjustments
            lang_settings = self.language_settings.get(language, self.language_settings["hi"])
            
            # Calculate final rate
            base_rate = profile_settings["rate"]
            rate_multiplier = lang_settings["rate_multiplier"] * speed
            final_rate = int(base_rate * rate_multiplier)
            
            # Set engine properties
            self.engine.setProperty('rate', final_rate)
            self.engine.setProperty('volume', min(1.0, profile_settings["volume"] * volume))
            
            logger.debug(
                "voice_configured",
                language=language,
                profile=voice_profile,
                rate=final_rate,
                volume=profile_settings["volume"] * volume
            )
            
        except Exception as e:
            logger.warning("voice_configuration_failed", error=str(e))
    
    def _preprocess_text(self, text: str, language: str) -> str:
        """Preprocess text for better pronunciation"""
        try:
            # Basic text cleaning
            processed_text = text.strip()
            
            # Language-specific preprocessing
            if language == "hi":
                # Hindi-specific preprocessing
                processed_text = self._preprocess_hindi(processed_text)
            elif language == "en":
                # English-specific preprocessing
                processed_text = self._preprocess_english(processed_text)
            
            # Common preprocessing
            processed_text = self._preprocess_common(processed_text)
            
            return processed_text
            
        except Exception as e:
            logger.warning("text_preprocessing_failed", error=str(e))
            return text
    
    def _preprocess_hindi(self, text: str) -> str:
        """Hindi-specific text preprocessing"""
        # Add pronunciation hints for common agricultural terms
        replacements = {
            "₹": "रुपये",
            "kg": "किलो",
            "quintal": "क्विंटल",
            "APMC": "ए पी एम सी",
            "mandi": "मंडी"
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _preprocess_english(self, text: str) -> str:
        """English-specific text preprocessing"""
        # Add pronunciation hints for Indian agricultural terms
        replacements = {
            "₹": "rupees",
            "quintal": "quintal",
            "APMC": "A P M C",
            "mandi": "mandi"
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _preprocess_common(self, text: str) -> str:
        """Common text preprocessing for all languages"""
        # Handle numbers and currency
        import re
        
        # Add pauses for better speech flow
        text = re.sub(r'([.!?])\s*', r'\1 ... ', text)
        
        # Handle abbreviations
        text = re.sub(r'\bDr\.', 'Doctor', text)
        text = re.sub(r'\bMr\.', 'Mister', text)
        text = re.sub(r'\bMrs\.', 'Misses', text)
        
        return text
    
    def get_available_voices(self) -> list:
        """Get list of available voices"""
        try:
            if not self.engine:
                return []
            
            voices = self.engine.getProperty('voices')
            voice_list = []
            
            for voice in voices:
                voice_info = {
                    "id": voice.id,
                    "name": voice.name,
                    "languages": getattr(voice, 'languages', []),
                    "gender": getattr(voice, 'gender', 'unknown')
                }
                voice_list.append(voice_info)
            
            return voice_list
            
        except Exception as e:
            logger.error("get_available_voices_failed", error=str(e))
            return []
    
    def get_voice_profiles(self) -> dict:
        """Get available voice profiles"""
        return {
            "profiles": list(self.voice_profiles.keys()),
            "default": "default",
            "descriptions": {
                "default": "Standard voice with balanced speed and tone",
                "male": "Male voice with slightly slower pace",
                "female": "Female voice with slightly faster pace",
                "child": "Higher pitched voice suitable for children",
                "slow": "Slower pace for better comprehension",
                "fast": "Faster pace for experienced users"
            }
        }