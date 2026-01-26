"""
Shared configuration settings for MandiAI services.
"""

import os
from typing import List, Dict, Any
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Application
    app_name: str = "MandiAI Assistant"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    
    # Database
    database_url: str = Field(env="DATABASE_URL", default="postgresql://mandi_user:mandi_password@localhost:5432/mandi_ai")
    redis_url: str = Field(env="REDIS_URL", default="redis://localhost:6379")
    influxdb_url: str = Field(env="INFLUXDB_URL", default="http://localhost:8086")
    influxdb_token: str = Field(env="INFLUXDB_TOKEN", default="mandi-admin-token")
    influxdb_org: str = Field(env="INFLUXDB_ORG", default="mandi-ai")
    influxdb_bucket: str = Field(env="INFLUXDB_BUCKET", default="price-data")
    
    # Security
    secret_key: str = Field(env="SECRET_KEY", default="your-secret-key-change-in-production")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # External APIs
    google_translate_api_key: str = Field(env="GOOGLE_TRANSLATE_API_KEY", default="")
    google_speech_api_key: str = Field(env="GOOGLE_SPEECH_API_KEY", default="")
    agmarknet_api_key: str = Field(env="AGMARKNET_API_KEY", default="")
    weather_api_key: str = Field(env="WEATHER_API_KEY", default="")
    
    # Communication
    twilio_account_sid: str = Field(env="TWILIO_ACCOUNT_SID", default="")
    twilio_auth_token: str = Field(env="TWILIO_AUTH_TOKEN", default="")
    whatsapp_api_key: str = Field(env="WHATSAPP_API_KEY", default="")
    
    # Voice Processing
    supported_languages: List[str] = [
        "hi", "en", "ta", "te", "bn", "mr", "gu", "kn", "ml", "pa"
    ]
    voice_confidence_threshold: float = 0.7
    audio_sample_rate: int = 16000
    
    # Price Discovery
    price_update_interval_hours: int = 4
    price_confidence_threshold: float = 0.8
    max_price_age_hours: int = 24
    
    # Trust and Safety
    min_trust_score: float = 0.0
    max_trust_score: float = 5.0
    fraud_risk_threshold: float = 0.7
    
    # Performance
    max_concurrent_users: int = 10000
    response_timeout_seconds: int = 30
    cache_ttl_seconds: int = 3600
    
    # Offline Mode
    offline_cache_days: int = 7
    sync_batch_size: int = 100
    
    class Config:
        env_file = ".env"
        case_sensitive = False


class LanguageConfig:
    """Language-specific configuration"""
    
    LANGUAGE_NAMES = {
        "hi": "हिंदी",
        "en": "English",
        "ta": "தமிழ்",
        "te": "తెలుగు",
        "bn": "বাংলা",
        "mr": "मराठी",
        "gu": "ગુજરાતી",
        "kn": "ಕನ್ನಡ",
        "ml": "മലയാളം",
        "pa": "ਪੰਜਾਬੀ"
    }
    
    DEFAULT_LANGUAGE = "hi"
    
    REGIONAL_DIALECTS = {
        "hi": ["Haryanvi", "Bhojpuri", "Rajasthani"],
        "en": ["Indian English"],
        "ta": ["Kongu Tamil", "Madras Tamil"],
        "te": ["Coastal Andhra", "Rayalaseema"],
        "bn": ["West Bengali", "Bangladeshi"],
        "mr": ["Pune Marathi", "Mumbai Marathi"],
        "gu": ["Kathiawadi", "Surti"],
        "kn": ["Mysore Kannada", "Coastal Kannada"],
        "ml": ["Central Kerala", "Malabar"],
        "pa": ["Majhi", "Doabi"]
    }


class MarketConfig:
    """Market-specific configuration"""
    
    MAJOR_MARKETS = {
        "Delhi": ["Azadpur Mandi", "Ghazipur Mandi", "Okhla Mandi"],
        "Maharashtra": ["Vashi APMC", "Pune APMC", "Nashik APMC"],
        "Tamil Nadu": ["Koyambedu Market", "Uzhavar Sandhai"],
        "Karnataka": ["Yeshwanthpur APMC", "KR Market"],
        "Telangana": ["Gaddiannaram Market", "Bowenpally Market"],
        "Andhra Pradesh": ["Rythu Bazaar", "Guntur Market"],
        "West Bengal": ["Sealdah Market", "Mechua Market"],
        "Gujarat": ["Ahmedabad APMC", "Rajkot APMC"],
        "Punjab": ["Ludhiana Mandi", "Amritsar Mandi"],
        "Haryana": ["Karnal Mandi", "Sirsa Mandi"]
    }
    
    COMMODITY_CATEGORIES = {
        "Cereals": ["Rice", "Wheat", "Maize", "Barley", "Millets"],
        "Pulses": ["Arhar", "Moong", "Urad", "Chana", "Masur"],
        "Oilseeds": ["Groundnut", "Mustard", "Sunflower", "Soybean", "Sesame"],
        "Vegetables": ["Onion", "Potato", "Tomato", "Cabbage", "Cauliflower"],
        "Fruits": ["Apple", "Banana", "Orange", "Mango", "Grapes"],
        "Spices": ["Turmeric", "Coriander", "Cumin", "Cardamom", "Pepper"],
        "Cash Crops": ["Cotton", "Sugarcane", "Jute", "Tea", "Coffee"]
    }
    
    QUALITY_GRADES = {
        "FAQ": "Fair Average Quality",
        "SQ": "Superior Quality",
        "IQ": "Inferior Quality",
        "Grade A": "Premium Grade",
        "Grade B": "Standard Grade",
        "Grade C": "Lower Grade"
    }


class CulturalConfig:
    """Cultural and regional configuration"""
    
    NEGOTIATION_STYLES = {
        "North India": {
            "style": "Direct",
            "characteristics": ["Straightforward", "Quick decisions", "Relationship-based"],
            "communication_tips": ["Be respectful but firm", "Build rapport first", "Use Hindi or English"]
        },
        "South India": {
            "style": "Relationship-focused",
            "characteristics": ["Detailed discussions", "Family involvement", "Long-term thinking"],
            "communication_tips": ["Take time to build trust", "Respect hierarchy", "Use local language"]
        },
        "West India": {
            "style": "Business-oriented",
            "characteristics": ["Efficiency-focused", "Time-conscious", "Profit-driven"],
            "communication_tips": ["Be punctual", "Focus on benefits", "Provide clear terms"]
        },
        "East India": {
            "style": "Consultative",
            "characteristics": ["Group decisions", "Cultural sensitivity", "Detailed analysis"],
            "communication_tips": ["Include community leaders", "Respect traditions", "Allow discussion time"]
        }
    }
    
    CULTURAL_CONSIDERATIONS = {
        "Greeting": "Namaste is universally accepted",
        "Timing": "Avoid early morning or late evening calls",
        "Festivals": "Be aware of regional festivals and market closures",
        "Language": "Always offer communication in local language",
        "Respect": "Address elders and experienced traders with respect",
        "Patience": "Allow time for decision-making processes"
    }


# Global settings instance
settings = Settings()