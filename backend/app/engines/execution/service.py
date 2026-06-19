"""Execution engine (PRD §18). Auto buy/sell/SL/TP/trailing + order monitoring."""

from __future__ import annotations

from decimal import Decimal

from app.core.logging import get_logger
from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.execution.base import Broker, OrderRequest, OrderResult, OrderSide
from app.engines.execution.paper_broker import PaperBroker

_log = get_logger(__name__)

# PRD §18 execution functions.
EXECUTION_FUNCTIONS = (
    "auto_buy", "auto_sell", "auto_stop_loss", "auto_take_profit",
    "trailing_stop", "order_monitoring", "order_validation", "trade_logging",
)


class ExecutionEngine(StubEngine):
    name = "execution"

    def __init__(self, broker: Broker | None = None) -> None:
        self.broker = broker or PaperBroker()

    async def buy(self, symbol: str, qty: Decimal, *, limit_price: Decimal | None = None) -> Result[OrderResult]:
        """Paper BUY. Returns the broker fill result."""
        res = await self.broker.place_order(
            OrderRequest(symbol=symbol, side=OrderSide.BUY, qty=qty, limit_price=limit_price)
        )
        if res.status != "FILLED":
            return Result.no_trade(reason=f"buy rejected: {res.detail}", order_id=res.order_id)
        return Result.success(res, order_id=res.order_id, filled=str(res.filled_price))

    async def sell(self, symbol: str, qty: Decimal, *, limit_price: Decimal | None = None) -> Result[OrderResult]:
        """Paper SELL. Returns the broker fill result (incl. realized PnL via the trade row)."""
        res = await self.broker.place_order(
            OrderRequest(symbol=symbol, side=OrderSide.SELL, qty=qty, limit_price=limit_price)
        )
        if res.status != "FILLED":
            return Result.no_trade(reason=f"sell rejected: {res.detail}", order_id=res.order_id)
        return Result.success(res, order_id=res.order_id, filled=str(res.filled_price))

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"broker={self.broker.name} (paper)")
