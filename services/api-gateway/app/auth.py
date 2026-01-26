"""
Authentication utilities for API Gateway
"""

from typing import Optional, Dict, Any
from jose import JWTError, jwt
from .config import settings


def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        return payload
    except JWTError:
        return None


def create_service_token(service_name: str) -> str:
    """Create a service-to-service authentication token"""
    payload = {
        "service": service_name,
        "type": "service"
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)