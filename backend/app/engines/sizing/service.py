"""Position sizing engine (PRD §17). Min RR 1:2, preferred 1:3."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.core.result import Result
from app.core.units import Money, Percent
from app.engines._engine_base import EngineHealth, StubEngine

MIN_RR = Decimal("2")  # 1:2 minimum (PRD §17)
PREFERRED_RR = Decimal("3")  # 1:3 preferred


@dataclass(frozen=True, slots=True)
class PositionPlan:
    size: Money
    shares: Decimal
    stop_loss: Money
    take_profit: Money
    risk_reward: Decimal


def risk_reward(entry: Money, stop_loss: Money, take_profit: Money) -> Decimal:
    """R:R = reward / risk. Returns 0 if risk <= 0 (invalid setup)."""
    risk = entry.amount - stop_loss.amount
    reward = take_profit.amount - entry.amount
    if risk <= 0:
        return Decimal("0")
    return (reward / risk).quantize(Decimal("0.01"))


def shares_from_risk(
    capital: Money, entry: Money, stop_loss: Money, risk_per_trade: Percent
) -> Decimal:
    """Share count so the distance to stop equals ``risk_per_trade`` of capital."""
    risk_amount = capital.amount * risk_per_trade.as_fraction()
    per_share_risk = entry.amount - stop_loss.amount
    if per_share_risk <= 0:
        return Decimal("0")
    return (risk_amount / per_share_risk).quantize(Decimal("0"))


def size_from_risk(
    capital: Money, entry: Money, stop_loss: Money, risk_per_trade: Percent
) -> Money:
    """Position notional so the distance to stop equals ``risk_per_trade`` of capital."""
    shares = shares_from_risk(capital, entry, stop_loss, risk_per_trade)
    return Money.of(shares * entry.amount, capital.currency)


class SizingEngine(StubEngine):
    name = "sizing"

    async def compute(
        self,
        capital: Money,
        entry: Money,
        stop_loss: Money,
        take_profit: Money,
        risk_pct: Percent,
    ) -> Result[PositionPlan]:
        """Validate RR (>= MIN_RR) and return a position plan sized by risk."""
        rr = risk_reward(entry, stop_loss, take_profit)
        if rr < MIN_RR:
            return Result.no_trade(
                reason=f"RR {rr} below minimum {MIN_RR}",
                entry=str(entry),
                rr=str(rr),
            )
        if entry.amount <= 0 or stop_loss.amount <= 0 or take_profit.amount <= 0:
            return Result.no_trade(reason="invalid prices (entry/stop/tp must be > 0)")
        shares = shares_from_risk(capital, entry, stop_loss, risk_pct)
        if shares <= 0:
            return Result.no_trade(reason="risk distance is zero; cannot size")
        return Result.success(
            PositionPlan(
                size=Money.of(shares * entry.amount, capital.currency),
                shares=shares,
                stop_loss=stop_loss,
                take_profit=take_profit,
                risk_reward=rr,
            ),
            rr=str(rr),
            shares=str(shares),
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"min_rr={MIN_RR} preferred={PREFERRED_RR}")
