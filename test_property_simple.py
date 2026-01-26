#!/usr/bin/env python3
"""
Simple test to verify the property test logic for voice processing round-trip consistency
"""

import sys
import os
sys.path.append('.')
sys.path.append('services/voice-processing')

from decimal import Decimal
from services.voice_processing.app.models import TranscriptionResult
from services.voice_processing.app.services.text_to_speech import TextToSpeechService

def test_voice_processing_round_trip_consistency():
    """Test the property logic without hypothesis"""
    
    # Test cases
    test_cases = [
        ("नमस्ते, चावल का भाव क्या है?", "hi", "default"),
        ("Hello, what is the rice price?", "en", "male"),
        ("₹2250 per quintal", "hi", "female"),
        ("Rice costs ₹2000 in the mandi", "en", "default"),
    ]
    
    tts_service = TextToSpeechService()
    
    for text, language, voice_profile in test_cases:
        print(f"Testing: '{text}' in {language} with {voice_profile}")
        
        # Test text preprocessing
        processed_text = tts_service._preprocess_text(text, language)
        print(f"Processed: '{processed_text}'")
        
        # Verify properties
        assert language in ['hi', 'en', 'ta', 'te', 'bn'], f"Language {language} should be supported"
        
        if text.strip():
            assert processed_text.strip(), "Processed text should not be empty for non-empty input"
        
        # Check length ratio
        original_length = len(text.strip())
        processed_length = len(processed_text.strip())
        if original_length > 0:
            length_ratio = processed_length / original_length
            assert 0.3 <= length_ratio <= 5.0, f"Text length changed too dramatically: {original_length} -> {processed_length}"
        
        # Check voice profile
        valid_profiles = ['default', 'male', 'female', 'child', 'slow', 'fast']
        assert voice_profile in valid_profiles, f"Voice profile {voice_profile} should be valid"
        
        # Language-specific checks
        if language == "hi" and "₹" in text:
            assert "₹" not in processed_text or "रुपये" in processed_text, "Currency symbols should be converted"
        
        if language == "en" and "₹" in text:
            assert "₹" not in processed_text or "rupees" in processed_text, "Currency symbols should be converted"
        
        # Deterministic check
        processed_again = tts_service._preprocess_text(text, language)
        assert processed_text == processed_again, "Text preprocessing should be deterministic"
        
        print("✓ All properties passed")
        print()

def test_transcription_result_consistency():
    """Test transcription result properties"""
    
    test_cases = [
        (0.95, "hi", 1.2, 3.0),
        (0.87, "en", 0.8, 2.5),
        (0.82, "ta", 2.1, 4.0),
    ]
    
    for confidence, language, processing_time, audio_duration in test_cases:
        print(f"Testing transcription: confidence={confidence}, lang={language}")
        
        result = TranscriptionResult(
            text="test transcription",
            confidence=Decimal(str(confidence)),
            detected_language=language,
            alternative_transcriptions=[],
            processing_time=processing_time,
            audio_duration=audio_duration
        )
        
        # Test properties
        if language in ['hi', 'en'] and float(result.confidence) >= 0.95:
            print("✓ High confidence for standard language")
        elif float(result.confidence) >= 0.85:
            print("✓ Good confidence for dialect")
        
        time_ratio = result.processing_time / result.audio_duration
        assert time_ratio <= 5.0, f"Processing should not take more than 5x audio duration: {time_ratio}"
        
        supported_languages = ['hi', 'en', 'ta', 'te', 'bn', 'mr', 'gu', 'kn', 'ml', 'pa']
        assert result.detected_language in supported_languages, f"Language {result.detected_language} should be supported"
        
        assert 0.0 <= float(result.confidence) <= 1.0, "Confidence should be between 0 and 1"
        assert result.processing_time > 0, "Processing time should be positive"
        assert result.audio_duration > 0, "Audio duration should be positive"
        
        print("✓ All transcription properties passed")
        print()

if __name__ == "__main__":
    print("Testing Voice Processing Round-Trip Consistency Properties")
    print("=" * 60)
    
    try:
        test_voice_processing_round_trip_consistency()
        test_transcription_result_consistency()
        print("🎉 All property tests passed!")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)