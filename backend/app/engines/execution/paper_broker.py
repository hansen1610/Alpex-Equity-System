"""Paper broker — in-memory simulated execution (PRD §18, §26: paper-only until validated)."""

from __future__ import annotations

import uuid
from decimal import Decimal

from app.core.logging import get_logger
from app.engines.execution.base import OrderRequest, OrderResult

_log = get_logger(__name__)


class PaperBroker:
    """Fills at the prevailing provider quote; tracks a toy position book. Phase 4 flesh-out."""

    name = "paper"

    def __init__(self) -> None:
        self._positions: dict[str, Decimal] = {}

    async def place_order(self, request: OrderRequest) -> OrderResult:
        # Phase 4: resolve fill price from the market-data provider and update the book.
        oid = uuid.uuid4().hex[:12]
        _log.info("paper.order", order_id=oid, symbol=request.symbol, side=request.side.value)
        return OrderResult(order_id=oid, status="PENDING", filled_price=None, detail="paper broker stub")

    async def cancel_order(self, order_id: str) -> bool:
        return True

    async def get_position(self, symbol: str) -> Decimal:
        return self._positions.get(symbol, Decimal("0"))


# Satisfies the Broker protocol structurally.
BrokerLike = PaperBroker
