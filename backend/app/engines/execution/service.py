"""Execution engine (PRD §18). Auto buy/sell/SL/TP/trailing + order monitoring."""

from __future__ import annotations

from app.engines._engine_base import StubEngine
from app.engines.execution.base import Broker
from app.engines.execution.paper_broker import PaperBroker

# PRD §18 execution functions.
EXECUTION_FUNCTIONS = (
    "auto_buy", "auto_sell", "auto_stop_loss", "auto_take_profit",
    "trailing_stop", "order_monitoring", "order_validation", "trade_logging",
)


class ExecutionEngine(StubEngine):
    name = "execution"

    def __init__(self, broker: Broker | None = None) -> None:
        self.broker = broker or PaperBroker()

    async def execute(self, signal: object) -> object:
        raise NotImplementedError("execution wiring lands in Phase 4")
