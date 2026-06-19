"""PRD §15 validation checks (volume, liquidity, market breadth, sector).

Pure functions — the orchestrator builds a :class:`ValidationContext` from bars +
the latest ranking cycle and hands it to ``DecisionEngine.decide``. trend/AI/risk
remain in ``service.py``. When context data is missing a check returns ``pending``
(risk-first: pending still blocks a TRADE in strict mode).
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import fmean

from app.schemas.marketdata import OHLCVBar

LOOKBACK = 20


@dataclass(frozen=True, slots=True)
class ValidationContext:
    """Context the decision engine needs beyond features/consensus/risk."""

    bars: list[OHLCVBar] | None = None
    breadth_positive: bool | None = None
    sector_leading: bool | None = None
    liquidity_min_notional: float = 1_000_000_000.0  # IDR daily notional floor


def validate_volume(bars: list[OHLCVBar] | None) -> str:
    """Last-bar volume vs 20-bar average (PRD §10/§15 volume confirmation)."""
    if not bars or len(bars) < LOOKBACK:
        return "pending"
    last = float(bars[-1].volume)
    avg = fmean(float(b.volume) for b in bars[-LOOKBACK:])
    return "pass" if avg > 0 and last >= avg else "fail"


def validate_liquidity(bars: list[OHLCVBar] | None, min_notional: float) -> str:
    """Average daily notional (volume*close) above the floor (PRD §10/§15 liquidity)."""
    if not bars or len(bars) < LOOKBACK:
        return "pending"
    notional = fmean(float(b.volume) * float(b.close) for b in bars[-LOOKBACK:])
    return "pass" if notional >= min_notional else "fail"


def validate_breadth(breadth_positive: bool | None) -> str:
    """Market breadth: more advancers than decliners in the latest scan (PRD §9)."""
    return "pending" if breadth_positive is None else ("pass" if breadth_positive else "fail")


def validate_sector(sector_leading: bool | None) -> str:
    """Sector strength: symbol's sector is among the leading sectors (PRD §9/§15)."""
    return "pending" if sector_leading is None else ("pass" if sector_leading else "fail")
