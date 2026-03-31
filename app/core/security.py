"""
API Key Authentication
"""

from typing import Optional

from fastapi import Header, HTTPException

from app.core.config import settings


def verify_api_key(authorization: Optional[str] = Header(None)) -> None:
    """Validate Bearer token against the configured API key."""
    expected = settings.api_key
    if expected and (authorization is None or authorization != f"Bearer {expected}"):
        raise HTTPException(status_code=401, detail="Unauthorized")


def verify_admin_key(authorization: Optional[str] = Header(None)) -> None:
    """Validate Bearer token against the configured admin key."""
    expected = settings.admin_key
    if expected and (authorization is None or authorization != f"Bearer {expected}"):
        raise HTTPException(status_code=401, detail="Unauthorized")


def verify_anthropic_key(
    x_api_key: Optional[str] = Header(None, alias="x-api-key"),
) -> None:
    """Validate x-api-key header (Anthropic-style auth)."""
    expected = settings.api_key
    if expected and (x_api_key is None or x_api_key != expected):
        raise HTTPException(status_code=401, detail="Unauthorized")
