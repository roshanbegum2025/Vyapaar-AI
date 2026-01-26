"""
Shared data models for MandiAI services.
These models define the common data structures used across all microservices.
"""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field


class UserType(str, Enum):
    FARMER = "FARMER"
    TRADER = "TRADER"
    BUYER = "BUYER"
    INSTITUTION = "INSTITUTION"


class VerificationStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    PHONE_VERIFIED = "PHONE_VERIFIED"
    DOCUMENT_VERIFIED = "DOCUMENT_VERIFIED"
    FULLY_VERIFIED = "FULLY_VERIFIED"


class TransactionStatus(str, Enum):
    INITIATED = "INITIATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    DISPUTED = "DISPUTED"


class NegotiationAction(str, Enum):
    OFFER = "OFFER"
    COUNTER_OFFER = "COUNTER_OFFER"
    ACCEPT = "ACCEPT"
    REJECT = "REJECT"


class Location(BaseModel):
    state: str
    district: str
    market: str
    coordinates: Optional[tuple[float, float]] = None


class UserPreferences(BaseModel):
    voice_profile: str = "default"
    communication_style: str = "CASUAL"  # FORMAL or CASUAL
    notification_settings: Dict[str, bool] = Field(default_factory=dict)
    privacy_settings: Dict[str, bool] = Field(default_factory=dict)


class User(BaseModel):
    id: UUID
    phone_number: str
    preferred_language: str = "hi"
    user_type: UserType
    location: Location
    trust_score: Decimal = Decimal("0.00")
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    preferences: UserPreferences = Field(default_factory=UserPreferences)
    created_at: datetime
    updated_at: datetime
    last_active: datetime


class SeasonalPattern(BaseModel):
    harvest_months: List[int]
    peak_supply_months: List[int]
    price_volatility_index: Decimal


class QualityGrade(BaseModel):
    grade: str
    description: str
    price_multiplier: Decimal
    identification_criteria: List[str]


class LocalizedName(BaseModel):
    language: str
    name: str
    regional_variants: List[str] = Field(default_factory=list)


class Commodity(BaseModel):
    id: UUID
    name: str
    category: str
    varieties: List[str] = Field(default_factory=list)
    seasonality: SeasonalPattern
    quality_grades: List[QualityGrade] = Field(default_factory=list)
    standard_units: List[str] = Field(default_factory=list)
    regional_names: List[LocalizedName] = Field(default_factory=list)


class WeatherData(BaseModel):
    temperature: float
    rainfall: float
    humidity: float
    weather_condition: str
    impact: str  # POSITIVE, NEGATIVE, NEUTRAL


class MarketData(BaseModel):
    id: UUID
    market: str
    commodity: str
    date: datetime
    min_price: Decimal
    max_price: Decimal
    modal_price: Decimal
    arrivals: int
    data_source: str
    confidence: Decimal
    weather_conditions: Optional[WeatherData] = None


class PriceData(BaseModel):
    commodity: str
    market: str
    min_price: Decimal
    max_price: Decimal
    modal_price: Decimal
    timestamp: datetime
    confidence: Decimal
    data_age: int  # in hours


class PricingFactor(BaseModel):
    factor: str
    impact: str
    weight: Decimal


class PriceRange(BaseModel):
    min_fair_price: Decimal
    max_fair_price: Decimal
    recommended_price: Decimal
    confidence: Decimal
    factors: List[PricingFactor] = Field(default_factory=list)


class PriceHistory(BaseModel):
    commodity: str
    market: str
    prices: List[PriceData]
    trend: str  # INCREASING, DECREASING, STABLE
    seasonal_pattern: Optional[SeasonalPattern] = None


class TrendAnalysis(BaseModel):
    commodity: str
    region: str
    trend_direction: str
    confidence: Decimal
    factors: List[str]
    forecast: List[Decimal]


class MarketSignals(BaseModel):
    commodity: str
    supply_signal: str  # HIGH, MEDIUM, LOW
    demand_signal: str  # HIGH, MEDIUM, LOW
    price_pressure: str  # UPWARD, DOWNWARD, NEUTRAL
    confidence: Decimal


class EmotionAnalysis(BaseModel):
    primary_emotion: str
    emotion_confidence: Decimal
    stress_level: Decimal
    engagement_level: Decimal
    cultural_context: str


class NegotiationSuggestion(BaseModel):
    suggested_offer: Decimal
    reasoning: str
    confidence: Decimal
    cultural_considerations: List[str] = Field(default_factory=list)
    alternative_strategies: List[str] = Field(default_factory=list)


class AcceptancePrediction(BaseModel):
    probability: Decimal
    confidence: Decimal
    factors: List[str]
    recommended_action: str


class CulturalGuidance(BaseModel):
    region: str
    negotiation_style: str
    cultural_norms: List[str]
    communication_tips: List[str]


class TrustFactor(BaseModel):
    factor: str
    value: Decimal
    weight: Decimal
    description: str


class TrustScore(BaseModel):
    score: Decimal
    factors: List[TrustFactor]
    last_updated: datetime
    reliability: Decimal
    public_display: str


class FraudAssessment(BaseModel):
    risk_level: str  # LOW, MEDIUM, HIGH
    confidence: Decimal
    risk_factors: List[str]
    recommended_actions: List[str]


class BiasAssessment(BaseModel):
    bias_detected: bool
    bias_type: Optional[str] = None
    confidence: Decimal
    affected_groups: List[str] = Field(default_factory=list)
    mitigation_suggestions: List[str] = Field(default_factory=list)


class TranscriptionResult(BaseModel):
    text: str
    confidence: Decimal
    detected_language: str
    alternative_transcriptions: List[str] = Field(default_factory=list)


class LanguageDetectionResult(BaseModel):
    language: str
    confidence: Decimal
    alternative_languages: List[tuple[str, Decimal]] = Field(default_factory=list)


class TranslationResult(BaseModel):
    translated_text: str
    confidence: Decimal
    alternative_translations: List[str] = Field(default_factory=list)
    preserved_terms: List[str] = Field(default_factory=list)


class TerminologyResult(BaseModel):
    commodity: str
    language: str
    terms: Dict[str, str]
    regional_variants: Dict[str, List[str]] = Field(default_factory=dict)


class NegotiationStep(BaseModel):
    timestamp: datetime
    actor: str
    action: NegotiationAction
    amount: Decimal
    emotional_tone: Optional[EmotionAnalysis] = None
    ai_suggestion: Optional[NegotiationSuggestion] = None


class Transaction(BaseModel):
    id: UUID
    buyer_id: UUID
    seller_id: UUID
    commodity_id: UUID
    market_id: UUID
    quantity: Decimal
    unit: str
    agreed_price: Optional[Decimal] = None
    market_price: Optional[Decimal] = None
    negotiation_history: List[NegotiationStep] = Field(default_factory=list)
    status: TransactionStatus = TransactionStatus.INITIATED
    payment_method: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class APIResponse(BaseModel):
    """Standard API response format for all services"""
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthCheck(BaseModel):
    """Health check response for all services"""
    service: str
    status: str
    version: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    dependencies: Dict[str, str] = Field(default_factory=dict)