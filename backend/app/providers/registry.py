"""Provider registry / factory.

Selection is driven by ``config.data_provider``. New providers (BEI, broker) plug
in by implementing :class:`app.providers.base.MarketDataProvider` and adding a
branch here — engine code never changes (it depends on the protocol).
"""

from __future__ import annotations

from app.core.config import get_settings
from app.core.exceptions import ConfigurationError
from app.core.logging import get_logger
from app.providers.base import MarketDataProvider
from app.providers.yfinance_provider import YFinanceProvider

_log = get_logger(__name__)

_provider: MarketDataProvider | None = None


def build_provider(name: str | None = None) -> MarketDataProvider:
    s = get_settings()
    name = (name or s.data_provider).lower()
    if name == "yfinance":
        return YFinanceProvider()
    if name == "broker":
        from app.providers.broker_provider import BrokerProvider

        return BrokerProvider()
    if name == "bei":
        raise ConfigurationError(
            "BEI direct feed requires an authorized IDX partner (Tier 1); "
            "use 'broker' with a Tier-2 broker API or 'yfinance' for development"
        )
    raise ConfigurationError(f"unknown data provider: {name}")


def get_provider() -> MarketDataProvider:
    global _provider
    if _provider is None:
        _provider = build_provider()
        _log.info("provider.selected", provider=_provider.name)
    return _provider


def set_provider(provider: MarketDataProvider) -> None:
    """Test seam: inject a provider (e.g. a fake) and reset the cached one."""
    global _provider
    _provider = provider
