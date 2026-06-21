"""Composite signal scoring (user-defined weights).

The master signal combines three independent sources:
  - **Trend** (40% default): EMA alignment + market structure from features.
  - **AI Forecast** (40% default): consensus confidence when actionable.
  - **Fibonacci** (20% default): the fib setup confidence score.

Fibonacci is deliberately NOT the primary signal — it's a confluence factor at 20%.
Weights are user-customizable via /settings (signal_weight_trend/ai/fib).
"""

from __future__ import annotations

from app.schemas.consensus import ConsensusOutcome
from app.schemas.features import FeatureVector
from app.schemas.fibonacci import FibSetup


def trend_score(features: FeatureVector) -> float:
    """0-100 from EMA stack alignment + structure bonus (same logic as ranking._trend_score)."""
    if features.ema20 and features.ema50 and features.ema200:
        if features.ema20 > features.ema50 > features.ema200:
            base = 90.0
        elif features.ema20 < features.ema50 < features.ema200:
            base = 10.0
        elif features.ema20 > features.ema50:
            base = 65.0
        else:
            base = 40.0
    else:
        base = 50.0
    if features.bullish:
        base += 10.0
    if features.bearish:
        base -= 15.0
    return max(0.0, min(100.0, base))


def ai_score(consensus: ConsensusOutcome) -> float:
    """0-100: consensus confidence when actionable (BUY/SELL, not NO_TRADE)."""
    if consensus.grade == "NO_TRADE":
        return 0.0
    return consensus.confidence if consensus.direction in {"BUY", "SELL"} else 0.0


def fib_score(fib: FibSetup | None) -> float:
    """0-100: the fib setup's confidence score. Neutral (50) if no fib data."""
    return fib.score if fib else 50.0


def compute_composite(
    trend: float, ai: float, fib: float, *, wt: float, wa: float, wf: float
) -> float:
    """Weighted average of the three sub-scores. Returns 0-100."""
    total = wt + wa + wf
    if total <= 0:
        return 0.0
    return round((trend * wt + ai * wa + fib * wf) / total, 2)
