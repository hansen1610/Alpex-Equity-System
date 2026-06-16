"""Performance metrics (PRD §22, §26 targets). Pure functions over trade results."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

# PRD §26 success targets.
TARGETS = {"profit_factor": 1.8, "sharpe_ratio": 1.5, "max_drawdown": 0.10}


@dataclass(frozen=True, slots=True)
class Trade:
    """A closed trade. ``pnl_fraction`` is the realized return (0.02 == +2%)."""

    pnl_fraction: float
    rr: float | None = None


def _returns(trades: list[Trade]) -> np.ndarray:
    return np.array([t.pnl_fraction for t in trades], dtype=float)


def win_rate(trades: list[Trade]) -> float:
    if not trades:
        return 0.0
    wins = sum(1 for t in trades if t.pnl_fraction > 0)
    return 100.0 * wins / len(trades)


def profit_factor(trades: list[Trade]) -> float:
    gains = sum(t.pnl_fraction for t in trades if t.pnl_fraction > 0)
    losses = -sum(t.pnl_fraction for t in trades if t.pnl_fraction < 0)
    if losses == 0:
        return float("inf") if gains > 0 else 0.0
    return gains / losses


def average_rr(trades: list[Trade]) -> float:
    rrs = [t.rr for t in trades if t.rr is not None]
    return float(np.mean(rrs)) if rrs else 0.0


def expectancy(trades: list[Trade]) -> float:
    if not trades:
        return 0.0
    return float(np.mean(_returns(trades)))


def max_drawdown(trades: list[Trade]) -> float:
    """Peak-to-trough drawdown as a positive fraction (0.10 == 10%)."""
    r = _returns(trades)
    if r.size == 0:
        return 0.0
    equity = np.cumprod(1.0 + r)
    running_max = np.maximum.accumulate(equity)
    dd = (equity - running_max) / running_max
    return float(-dd.min()) if dd.size else 0.0


def sharpe_ratio(trades: list[Trade], periods_per_year: int = 252, rf: float = 0.0) -> float:
    r = _returns(trades)
    if r.size < 2:
        return 0.0
    sd = float(np.std(r, ddof=1))
    if sd <= 1e-12:  # effectively zero variance (float noise) -> undefined, treat as 0
        return 0.0
    excess = float(np.mean(r)) - rf / periods_per_year
    return excess / sd * np.sqrt(periods_per_year)


def sortino_ratio(trades: list[Trade], periods_per_year: int = 252, rf: float = 0.0) -> float:
    r = _returns(trades)
    if r.size < 2:
        return 0.0
    downside = r[r < 0]
    if downside.size == 0:
        return float("inf")
    dsd = float(np.std(downside, ddof=1)) if downside.size > 1 else float(np.sqrt(np.mean(downside**2)))
    if dsd <= 1e-12:
        return 0.0
    excess = float(np.mean(r)) - rf / periods_per_year
    return excess / dsd * np.sqrt(periods_per_year)


def evaluate(trades: list[Trade]) -> dict[str, float]:
    """Compute the full PRD §22 metric set."""
    return {
        "win_rate": round(win_rate(trades), 2),
        "profit_factor": round(profit_factor(trades), 3),
        "sharpe_ratio": round(sharpe_ratio(trades), 3),
        "sortino_ratio": round(sortino_ratio(trades), 3),
        "average_rr": round(average_rr(trades), 2),
        "max_drawdown": round(max_drawdown(trades), 4),
        "expectancy": round(expectancy(trades), 5),
        "n_trades": float(len(trades)),
    }
