"""Risk policy helpers (PRD §16). Stubbed enforcement; real checks land with the
portfolio engine. Kept separate from ``service`` so impact of changing policy
math stays scoped (Gitnexus ``impact``)."""

from __future__ import annotations

from decimal import Decimal

from app.core.units import Percent


def position_risk_amount(capital: Decimal, per_trade_pct: Percent) -> Decimal:
    """Max capital at risk per trade = capital * per_trade_pct."""
    return capital * per_trade_pct.as_fraction()


def breach_reason(value_pct: float, limit_pct: Percent) -> str | None:
    if Decimal(str(value_pct)) > limit_pct.value:
        return f"{value_pct}% > limit {limit_pct}"
    return None
