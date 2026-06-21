"""Portfolio management (PRD §20). Cash, open positions, exposure, PnL."""

from __future__ import annotations

from decimal import Decimal

from app.core.db import get_session_factory
from app.core.result import Result
from app.core.runtime_settings import get_effective_settings
from app.db.repositories import portfolio_repo, position_repo
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.risk.limits import RiskLimits
from app.engines.risk.service import RiskSnapshot
from app.providers.registry import get_provider

PORTFOLIO_METRICS = (
    "portfolio_value", "cash_balance", "open_positions", "sector_allocation",
    "drawdown", "exposure", "pnl",
)


class PortfolioEngine(StubEngine):
    name = "portfolio"

    async def snapshot(self) -> Result[dict]:
        """Live portfolio snapshot. Quote failures leave unrealized PnL as None."""
        capital = Decimal(str(get_effective_settings().paper_capital))
        factory = get_session_factory()
        async with factory() as session:
            state = await portfolio_repo.get_or_init_state(session, capital)
            positions = await position_repo.list_open_positions(session)
            await session.commit()

        cash = Decimal(state.cash)
        provider = get_provider()
        rows = []
        market_value = Decimal("0")
        cost_basis = Decimal("0")
        for p in positions:
            qty = Decimal(p.qty)
            avg = Decimal(p.avg_price)
            cost = qty * avg
            quote = await provider.get_quote(p.symbol)
            if quote.ok:
                price = Decimal(str(quote.data.price))
                unrealized = (price - avg) * qty
                mval = qty * price
                rows.append({
                    "symbol": p.symbol, "qty": float(qty), "avg_price": float(avg),
                    "last_price": float(price), "market_value": float(mval),
                    "unrealized_pnl": float(unrealized),
                    "stop_loss": float(p.stop_loss) if p.stop_loss is not None else None,
                    "take_profit": float(p.take_profit) if p.take_profit is not None else None,
                })
                market_value += mval
                cost_basis += cost
            else:
                rows.append({
                    "symbol": p.symbol, "qty": float(qty), "avg_price": float(avg),
                    "last_price": None, "market_value": None, "unrealized_pnl": None,
                    "stop_loss": None, "take_profit": None,
                })
                cost_basis += cost

        total_value = cash + market_value
        pnl = total_value - capital
        exposure_pct = (market_value / total_value * Decimal("100")) if total_value > 0 else Decimal("0")
        pnl_pct = (pnl / capital * Decimal("100")) if capital > 0 else Decimal("0")

        return Result.success(
            {
                "capital": float(capital),
                "cash": float(cash),
                "portfolio_value": float(total_value),
                "market_value": float(market_value),
                "cost_basis": float(cost_basis),
                "exposure_pct": float(exposure_pct),
                "pnl": float(pnl),
                "pnl_pct": float(pnl_pct),
                "open_positions": len(positions),
                "positions": rows,
            },
            positions=len(positions),
        )

    async def risk_snapshot(self) -> RiskSnapshot:
        """Build a RiskSnapshot (PRD §16) from the portfolio for the risk engine.

        Daily loss is approximated as current PnL% vs capital (paper Phase 4);
        a proper daily window lands with the evaluation engine.
        """
        limits = RiskLimits.from_settings(get_effective_settings())
        snap_res = await self.snapshot()
        if not snap_res.ok:
            return RiskSnapshot(
                daily_loss_pct=limits.daily_loss_pct,
                weekly_loss_pct=limits.weekly_loss_pct,
                drawdown_pct=limits.max_drawdown_pct,
                exposure_pct=limits.max_exposure_pct,
            )
        d = snap_res.data
        loss = max(0.0, -d["pnl_pct"])  # positive loss %
        from app.core.units import Percent

        return RiskSnapshot(
            daily_loss_pct=Percent.of(loss),
            weekly_loss_pct=Percent.of(loss),
            drawdown_pct=Percent.of(loss),
            exposure_pct=Percent.of(d["exposure_pct"]),
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail="cash + positions + exposure + pnl")
