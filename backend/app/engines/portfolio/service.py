"""Portfolio management (PRD §20). Holdings, exposure, drawdown, PnL."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import StubEngine

PORTFOLIO_METRICS = (
    "portfolio_value", "cash_balance", "open_positions", "sector_allocation",
    "drawdown", "exposure", "pnl",
)


class PortfolioEngine(StubEngine):
    name = "portfolio"

    async def snapshot(self) -> Result[dict]:
        """Return the current portfolio snapshot feeding the risk engine. Phase 3+."""
        raise NotImplementedError("portfolio snapshot lands in Phase 3")
