"""Phase 4 integration: paper BUY -> portfolio snapshot shows the position (DB-gated)."""

from __future__ import annotations

from decimal import Decimal

import pytest

from app.engines.execution.base import OrderRequest, OrderSide
from app.engines.execution.paper_broker import PaperBroker
from app.engines.portfolio.service import PortfolioEngine

pytestmark = pytest.mark.asyncio


async def test_paper_buy_then_portfolio(seeded, db_ready):
    broker = PaperBroker()
    res = await broker.place_order(
        OrderRequest(symbol="TESTX", side=OrderSide.BUY, qty=Decimal("100"), limit_price=Decimal("1000"))
    )
    assert res.status == "FILLED"
    assert res.filled_price == Decimal("1000")

    snap = await PortfolioEngine().snapshot()
    assert snap.ok
    assert snap.data["open_positions"] >= 1
    assert any(p["symbol"] == "TESTX" for p in snap.data["positions"])
    # cash reduced by notional (100 * 1000 = 100,000); capital starts at paper_capital
    assert snap.data["cash"] < snap.data["capital"]
