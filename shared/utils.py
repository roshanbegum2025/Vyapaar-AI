"""
Shared utility functions for MandiAI services.
"""

import hashlib
import json
import logging
import re
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any, Dict, List, Optional, Union
from uuid import UUID

import structlog
from passlib.context import CryptContext
from jose import JWTError, jwt

from .config import settings


# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode a JWT token"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


def normalize_phone_number(phone: str) -> str:
    """Normalize phone number to standard format"""
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)
    
    # Handle Indian phone numbers
    if len(digits) == 10:
        return f"+91{digits}"
    elif len(digits) == 12 and digits.startswith("91"):
        return f"+{digits}"
    elif len(digits) == 13 and digits.startswith("91"):
        return f"+{digits}"
    else:
        return phone  # Return as-is if format is unclear


def validate_phone_number(phone: str) -> bool:
    """Validate Indian phone number format"""
    normalized = normalize_phone_number(phone)
    pattern = r'^\+91[6-9]\d{9}$'
    return bool(re.match(pattern, normalized))


def generate_user_id(phone_number: str) -> str:
    """Generate a consistent user ID from phone number"""
    normalized_phone = normalize_phone_number(phone_number)
    return hashlib.sha256(normalized_phone.encode()).hexdigest()[:16]


def sanitize_text(text: str) -> str:
    """Sanitize text input for safety"""
    # Remove potentially harmful characters
    sanitized = re.sub(r'[<>"\']', '', text)
    # Limit length
    return sanitized[:1000]


def format_currency(amount: Union[Decimal, float], currency: str = "INR") -> str:
    """Format currency amount for display"""
    if isinstance(amount, float):
        amount = Decimal(str(amount))
    
    if currency == "INR":
        # Indian numbering system (lakhs, crores)
        if amount >= 10000000:  # 1 crore
            return f"₹{amount/10000000:.2f} Cr"
        elif amount >= 100000:  # 1 lakh
            return f"₹{amount/100000:.2f} L"
        elif amount >= 1000:  # 1 thousand
            return f"₹{amount/1000:.2f} K"
        else:
            return f"₹{amount:.2f}"
    else:
        return f"{amount:.2f} {currency}"


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates in kilometers"""
    from math import radians, cos, sin, asin, sqrt
    
    # Convert decimal degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Radius of earth in kilometers
    return c * r


def get_market_region(state: str) -> str:
    """Get market region based on state"""
    north_states = ["Delhi", "Punjab", "Haryana", "Uttar Pradesh", "Uttarakhand", "Himachal Pradesh", "Jammu and Kashmir"]
    south_states = ["Tamil Nadu", "Karnataka", "Andhra Pradesh", "Telangana", "Kerala"]
    west_states = ["Maharashtra", "Gujarat", "Rajasthan", "Goa"]
    east_states = ["West Bengal", "Odisha", "Jharkhand", "Bihar", "Assam", "Tripura", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Arunachal Pradesh", "Sikkim"]
    
    if state in north_states:
        return "North India"
    elif state in south_states:
        return "South India"
    elif state in west_states:
        return "West India"
    elif state in east_states:
        return "East India"
    else:
        return "Central India"


def detect_language_from_text(text: str) -> str:
    """Simple language detection based on script"""
    # Devanagari script (Hindi, Marathi, etc.)
    if re.search(r'[\u0900-\u097F]', text):
        return "hi"
    # Tamil script
    elif re.search(r'[\u0B80-\u0BFF]', text):
        return "ta"
    # Telugu script
    elif re.search(r'[\u0C00-\u0C7F]', text):
        return "te"
    # Bengali script
    elif re.search(r'[\u0980-\u09FF]', text):
        return "bn"
    # Gujarati script
    elif re.search(r'[\u0A80-\u0AFF]', text):
        return "gu"
    # Kannada script
    elif re.search(r'[\u0C80-\u0CFF]', text):
        return "kn"
    # Malayalam script
    elif re.search(r'[\u0D00-\u0D7F]', text):
        return "ml"
    # Gurmukhi script (Punjabi)
    elif re.search(r'[\u0A00-\u0A7F]', text):
        return "pa"
    else:
        return "en"  # Default to English


def extract_numbers_from_text(text: str) -> List[float]:
    """Extract numeric values from text"""
    # Pattern to match numbers (including decimals and Indian numbering)
    pattern = r'\b\d+(?:,\d{3})*(?:\.\d+)?\b'
    matches = re.findall(pattern, text)
    numbers = []
    for match in matches:
        try:
            # Remove commas and convert to float
            number = float(match.replace(',', ''))
            numbers.append(number)
        except ValueError:
            continue
    return numbers


def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """Convert between different units commonly used in Indian markets"""
    # Weight conversions (all to kg as base)
    weight_conversions = {
        "kg": 1,
        "quintal": 100,
        "ton": 1000,
        "gram": 0.001,
        "pound": 0.453592
    }
    
    from_unit = from_unit.lower()
    to_unit = to_unit.lower()
    
    if from_unit in weight_conversions and to_unit in weight_conversions:
        # Convert to kg first, then to target unit
        kg_value = value * weight_conversions[from_unit]
        return kg_value / weight_conversions[to_unit]
    
    return value  # Return original if conversion not supported


def is_business_hours(state: str = None) -> bool:
    """Check if current time is within business hours for markets"""
    now = datetime.now()
    current_hour = now.hour
    
    # Most Indian markets operate from 6 AM to 6 PM
    # Some variations by region
    if state and state.lower() in ["delhi", "punjab", "haryana"]:
        # North Indian markets often start earlier
        return 4 <= current_hour <= 14
    else:
        # General market hours
        return 6 <= current_hour <= 18


def calculate_trust_score_change(
    current_score: Decimal,
    transaction_outcome: str,
    transaction_value: Decimal,
    user_history_length: int
) -> Decimal:
    """Calculate trust score change based on transaction outcome"""
    base_change = Decimal("0.1")
    
    # Adjust based on transaction outcome
    if transaction_outcome == "COMPLETED":
        change = base_change
    elif transaction_outcome == "CANCELLED":
        change = -base_change * Decimal("0.5")
    elif transaction_outcome == "DISPUTED":
        change = -base_change * Decimal("2.0")
    else:
        change = Decimal("0.0")
    
    # Adjust based on transaction value (higher value = more impact)
    value_multiplier = min(Decimal("2.0"), transaction_value / Decimal("10000"))
    change *= value_multiplier
    
    # Adjust based on user history (new users have more volatile scores)
    if user_history_length < 5:
        change *= Decimal("2.0")
    elif user_history_length < 20:
        change *= Decimal("1.5")
    
    # Ensure score stays within bounds
    new_score = current_score + change
    return max(Decimal("0.0"), min(Decimal("5.0"), new_score))


def log_user_action(
    user_id: str,
    action: str,
    details: Dict[str, Any],
    request_id: str = None
):
    """Log user action for audit and analytics"""
    log_data = {
        "user_id": user_id,
        "action": action,
        "details": details,
        "timestamp": datetime.utcnow().isoformat(),
        "request_id": request_id
    }
    logger.info("user_action", **log_data)


def create_cache_key(*args) -> str:
    """Create a consistent cache key from arguments"""
    key_parts = []
    for arg in args:
        if isinstance(arg, (dict, list)):
            key_parts.append(json.dumps(arg, sort_keys=True, default=str))
        else:
            key_parts.append(str(arg))
    
    key_string = ":".join(key_parts)
    return hashlib.md5(key_string.encode()).hexdigest()


def validate_uuid(uuid_string: str) -> bool:
    """Validate UUID format"""
    try:
        UUID(uuid_string)
        return True
    except ValueError:
        return False


def get_seasonal_factor(commodity: str, month: int) -> float:
    """Get seasonal price factor for a commodity in a given month"""
    # Simplified seasonal factors (in production, this would come from historical data)
    seasonal_patterns = {
        "rice": {1: 1.1, 2: 1.0, 3: 0.9, 4: 0.9, 5: 0.9, 6: 0.9, 
                7: 0.9, 8: 0.9, 9: 0.9, 10: 1.0, 11: 1.2, 12: 1.1},
        "wheat": {1: 0.9, 2: 0.9, 3: 0.8, 4: 0.8, 5: 1.0, 6: 1.1,
                 7: 1.1, 8: 1.0, 9: 1.0, 10: 1.0, 11: 1.0, 12: 0.9},
        "onion": {1: 1.2, 2: 1.3, 3: 1.1, 4: 0.9, 5: 0.8, 6: 0.8,
                 7: 0.8, 8: 0.9, 9: 1.0, 10: 1.1, 11: 1.2, 12: 1.2}
    }
    
    commodity_lower = commodity.lower()
    if commodity_lower in seasonal_patterns:
        return seasonal_patterns[commodity_lower].get(month, 1.0)
    
    return 1.0  # Default factor if commodity not found