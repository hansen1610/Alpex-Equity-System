"""FastAPI dependencies. Routers depend on these, never on concrete engines/providers."""

from __future__ import annotations

from app.core.db import get_session
from app.providers.base import MarketDataProvider
from app.providers.registry import get_provider

__all__ = ["get_provider_dep", "get_session"]


def get_provider_dep() -> MarketDataProvider:
    return get_provider()
