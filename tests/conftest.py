"""
Pytest configuration and fixtures for MandiAI tests
"""

import asyncio
import os
import tempfile
from typing import AsyncGenerator, Generator
from unittest.mock import Mock

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import sessionmaker
import redis.asyncio as redis

# Import shared modules
from shared.database import Base, get_async_session
from shared.models import User, Commodity, MarketData


# Test database configuration
TEST_DATABASE_URL = "sqlite:///./test.db"
TEST_ASYNC_DATABASE_URL = "sqlite+aiosqlite:///./test.db"
TEST_REDIS_URL = "redis://localhost:6379/1"  # Use database 1 for tests


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_engine():
    """Create test database engine"""
    engine = create_engine(TEST_DATABASE_URL, echo=False)
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
async def test_async_engine():
    """Create test async database engine"""
    engine = create_async_engine(TEST_ASYNC_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture
def test_session(test_engine):
    """Create test database session"""
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    session = TestingSessionLocal()
    yield session
    session.close()


@pytest.fixture
async def test_async_session(test_async_engine):
    """Create test async database session"""
    TestingAsyncSessionLocal = async_sessionmaker(
        test_async_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with TestingAsyncSessionLocal() as session:
        yield session


@pytest.fixture
async def test_redis():
    """Create test Redis client"""
    redis_client = redis.from_url(TEST_REDIS_URL, decode_responses=True)
    yield redis_client
    await redis_client.flushdb()  # Clear test database
    await redis_client.close()


@pytest.fixture
def mock_audio_file():
    """Create a mock audio file for testing"""
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
        # Write minimal WAV header and some dummy data
        wav_header = b'RIFF\x24\x08\x00\x00WAVEfmt \x10\x00\x00\x00\x01\x00\x01\x00\x44\xac\x00\x00\x88X\x01\x00\x02\x00\x10\x00data\x00\x08\x00\x00'
        dummy_audio_data = b'\x00\x00' * 1000  # 1000 samples of silence
        temp_file.write(wav_header + dummy_audio_data)
        temp_file.flush()
        
        yield temp_file.name
        
        # Cleanup
        os.unlink(temp_file.name)


@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "phone_number": "+919876543210",
        "preferred_language": "hi",
        "user_type": "FARMER",
        "state": "Maharashtra",
        "district": "Pune",
        "market": "Pune APMC",
        "trust_score": 3.5
    }


@pytest.fixture
def sample_commodity_data():
    """Sample commodity data for testing"""
    return {
        "name": "Rice",
        "category": "Cereals",
        "varieties": ["Basmati", "Non-Basmati"],
        "harvest_months": [10, 11, 12],
        "peak_supply_months": [11, 12, 1],
        "price_volatility_index": 0.15,
        "standard_units": ["Quintal", "Kg", "Ton"]
    }


@pytest.fixture
def sample_price_data():
    """Sample price data for testing"""
    return {
        "commodity": "Rice",
        "market": "Pune APMC",
        "min_price": 2000.0,
        "max_price": 2500.0,
        "modal_price": 2250.0,
        "arrivals": 1000,
        "data_source": "AGMARKNET",
        "confidence": 0.95
    }


@pytest.fixture
def mock_speech_recognition():
    """Mock speech recognition service"""
    mock = Mock()
    mock.transcribe_audio.return_value = {
        "text": "नमस्ते, चावल का भाव क्या है?",
        "confidence": 0.85,
        "detected_language": "hi",
        "alternative_transcriptions": [],
        "processing_time": 1.2,
        "audio_duration": 3.5
    }
    mock.detect_language.return_value = {
        "language": "hi",
        "confidence": 0.90,
        "alternative_languages": [("en", 0.1)],
        "processing_time": 0.8
    }
    return mock


@pytest.fixture
def mock_text_to_speech():
    """Mock text-to-speech service"""
    mock = Mock()
    mock.synthesize_speech.return_value = "/tmp/test_speech.wav"
    return mock


@pytest.fixture
def mock_translation_service():
    """Mock translation service"""
    mock = Mock()
    mock.translate.return_value = {
        "translated_text": "Hello, what is the price of rice?",
        "confidence": 0.92,
        "alternative_translations": [],
        "preserved_terms": ["rice"]
    }
    mock.detect_language.return_value = {
        "language": "hi",
        "confidence": 0.88
    }
    return mock


@pytest.fixture
def mock_price_discovery():
    """Mock price discovery service"""
    mock = Mock()
    mock.get_current_price.return_value = {
        "commodity": "Rice",
        "market": "Pune APMC",
        "min_price": 2000.0,
        "max_price": 2500.0,
        "modal_price": 2250.0,
        "confidence": 0.95,
        "data_age": 2
    }
    mock.get_fair_price_range.return_value = {
        "min_fair_price": 2100.0,
        "max_fair_price": 2400.0,
        "recommended_price": 2250.0,
        "confidence": 0.88,
        "factors": []
    }
    return mock


@pytest.fixture
def property_test_settings():
    """Settings for property-based tests"""
    return {
        "max_examples": 100,
        "deadline": 30000,  # 30 seconds
        "suppress_health_check": [],
        "verbosity": 1
    }


# Hypothesis strategies for property-based testing
from hypothesis import strategies as st

@pytest.fixture
def indian_phone_numbers():
    """Strategy for generating valid Indian phone numbers"""
    return st.builds(
        lambda prefix, number: f"+91{prefix}{number}",
        prefix=st.sampled_from(['6', '7', '8', '9']),
        number=st.text(alphabet='0123456789', min_size=9, max_size=9)
    )


@pytest.fixture
def indian_languages():
    """Strategy for generating supported Indian languages"""
    return st.sampled_from(['hi', 'en', 'ta', 'te', 'bn', 'mr', 'gu', 'kn', 'ml', 'pa'])


@pytest.fixture
def commodity_names():
    """Strategy for generating commodity names"""
    return st.sampled_from([
        'Rice', 'Wheat', 'Onion', 'Tomato', 'Cotton', 'Sugarcane',
        'Potato', 'Maize', 'Soybean', 'Groundnut', 'Turmeric', 'Chilli'
    ])


@pytest.fixture
def market_names():
    """Strategy for generating market names"""
    return st.sampled_from([
        'Azadpur Mandi', 'Vashi APMC', 'Koyambedu Market',
        'Gaddiannaram Market', 'Yeshwanthpur APMC', 'Pune APMC',
        'Nashik APMC', 'Ludhiana Mandi', 'Karnal Mandi'
    ])


@pytest.fixture
def price_values():
    """Strategy for generating realistic price values"""
    return st.floats(min_value=100.0, max_value=10000.0, allow_nan=False, allow_infinity=False)


@pytest.fixture
def confidence_values():
    """Strategy for generating confidence values"""
    return st.floats(min_value=0.0, max_value=1.0, allow_nan=False, allow_infinity=False)


# Test client fixtures for different services
@pytest.fixture
def voice_processing_client():
    """Test client for voice processing service"""
    from services.voice_processing.app.main import app
    return TestClient(app)


@pytest.fixture
def api_gateway_client():
    """Test client for API gateway"""
    from services.api_gateway.app.main import app
    return TestClient(app)