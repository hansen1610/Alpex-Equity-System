"""Provider unit tests.

The list_universe honesty check is pure (no network). The history check needs
network and skips gracefully when yfinance/Yahoo is unavailable.
"""

from __future__ import annotations

import pytest

from app.schemas.marketdata import Universe


async def test_list_universe_is_honest():
    """yfinance cannot enumerate an index — it must say so, never invent tickers."""
    from app.providers.yfinance_provider import YFinanceProvider

    res = await YFinanceProvider().list_universe(Universe.LQ45)
    assert not res.ok
    assert res.status.value == "INSUFFICIENT_DATA"


async def test_history_or_skip():
    pytest.importorskip("yfinance")
    from app.providers.yfinance_provider import YFinanceProvider

    res = await YFinanceProvider().get_history("BBCA", period="1mo")
    if not res.ok:
        pytest.skip(f"network/yfinance unavailable: {res.reason}")
    assert len(res.data) >= 10
    assert all(b.data_tier.value == 3 for b in res.data)
