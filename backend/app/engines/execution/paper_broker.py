"""Paper broker — DB-backed simulated execution (PRD §18, §26: paper-only until validated).

Each order is atomic: inserts a ``trade`` row, updates the ``position``, and adjusts
``portfolio_state.cash`` in one transaction. Fills at the prevailing provider quote
(or a supplied limit price). Never touches real money.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from decimal import Decimal

from app.core.db import get_session_factory
from app.core.logging import get_logger
from app.core.runtime_settings import get_effective_settings
from app.db.repositories import instrument_repo, portfolio_repo, position_repo, trade_repo
from app.engines.execution.base import OrderRequest, OrderResult
from app.providers.registry import get_provider

_log = get_logger(__name__)


class PaperBroker:
    """Implements the Broker protocol structurally. State persists in the DB."""

    name = "paper"

    async def place_order(self, request: OrderRequest) -> OrderResult:
        oid = uuid.uuid4().hex[:12]
        price = request.limit_price
        if price is None or price <= 0:
            quote = await get_provider().get_quote(request.symbol)
            if not quote.ok:
                _log.info("paper.no_quote", order_id=oid, symbol=request.symbol)
                return OrderResult(order_id=oid, status="REJECTED", filled_price=None, detail="no quote")
            price = Decimal(str(quote.data.price))

        qty = Decimal(request.qty)
        notional = (qty * price).quantize(Decimal("0.0001"))
        capital = Decimal(str(get_effective_settings().paper_capital))
        ts = datetime.now(UTC)

        factory = get_session_factory()
        async with factory() as session:
            inst = await instrument_repo.get_or_create_instrument(session, request.symbol)
            try:
                if request.side.value == "BUY":
                    await position_repo.apply_buy(session, inst.id, inst.symbol, qty, price)
                    await portfolio_repo.adjust_cash(session, -notional, capital=capital)
                    realized = Decimal("0")
                else:  # SELL
                    realized, _ = await position_repo.apply_sell(session, inst.id, qty, price)
                    await portfolio_repo.adjust_cash(session, notional, capital=capital)
                await trade_repo.insert_trade(
                    session,
                    {
                        "ts": ts,
                        "instrument_id": inst.id,
                        "symbol": inst.symbol,
                        "side": request.side.value,
                        "qty": qty,
                        "price": price,
                        "notional": notional,
                        "realized_pnl": realized,
                        "reason": "decision",
                        "source": "paper",
                    },
                )
                await session.commit()
            except Exception as exc:
                await session.rollback()
                _log.warning("paper.order_failed", order_id=oid, error=str(exc))
                return OrderResult(order_id=oid, status="REJECTED", filled_price=None, detail=str(exc))

        _log.info(
            "paper.filled",
            order_id=oid, symbol=request.symbol, side=request.side.value, qty=str(qty), price=str(price),
            realized=str(realized),
        )
        return OrderResult(order_id=oid, status="FILLED", filled_price=price)
