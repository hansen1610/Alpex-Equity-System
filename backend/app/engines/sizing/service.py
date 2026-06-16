"""Position sizing engine (PRD §17). Min RR 1:2, preferred 1:3."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.core.result import Result
from app.core.units import Money, Percent
from app.engines._engine_base import StubEngine

MIN_RR = Decimal("2")  # 1:2 minimum (PRD §17)
PREFERRED_RR = Decimal("3")  # 1:3 preferred


@dataclass(frozen=True, slots=True)
class PositionPlan:
    size: Money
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


def size_from_risk(capital: Money, entry: Money, stop_loss: Money, risk_per_trade: Percent) -> Money:
    """Position size so the distance to stop equals ``risk_per_trade`` of capital."""
    risk_amount = capital.amount * risk_per_trade.as_fraction()
    per_share_risk = entry.amount - stop_loss.amount
    if per_share_risk <= 0:
        return Money.of(0, capital.currency)
    shares = (risk_amount / per_share_risk).quantize(Decimal("0"))
    return Money.of(shares * entry.amount, capital.currency)


class SizingEngine(StubEngine):
    name = "sizing"

    async def compute(
        self, capital: Money, entry: Money, stop_loss: Money, take_profit: Money, risk_pct: Percent
    ) -> Result[PositionPlan]:
        """Validate RR and return a position plan. Lands in Phase 3."""
        raise NotImplementedError("full sizing plan lands in Phase 3 (risk engine dependency)")
