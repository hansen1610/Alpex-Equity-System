"""Stock ranking engine (PRD §12). 0-100 score, top 20.

Scores each feature vector across available components (trend, momentum, strength,
relative strength, risk) and ranks. ``partial=True`` until volume/sector/breadth/AI
components land in later phases — the score is real but incomplete.
"""

from __future__ import annotations

from collections.abc import Callable

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.schemas.features import FeatureVector
from app.schemas.ranking import RankingRead

# PRD §12 sub-scores. Weights normalize to 1.0 across the components available in Phase 2.
WEIGHTS: dict[str, float] = {
    "trend": 0.30,
    "momentum": 0.25,
    "strength": 0.15,
    "relative_strength": 0.15,
    "risk": 0.15,
}

TOP_N = 20


def _clamp(x: float) -> float:
    return max(0.0, min(100.0, x))


def _trend_score(fv: FeatureVector) -> float:
    if fv.ema20 and fv.ema50 and fv.ema200:
        if fv.ema20 > fv.ema50 > fv.ema200:
            base = 90.0  # stacked bullish
        elif fv.ema20 < fv.ema50 < fv.ema200:
            base = 10.0  # stacked bearish
        elif fv.ema20 > fv.ema50:
            base = 65.0
        else:
            base = 40.0
    else:
        base = 50.0
    if fv.bullish:
        base += 10.0
    if fv.bearish:
        base -= 15.0
    return _clamp(base)


def _momentum_score(fv: FeatureVector) -> float:
    rsi = fv.rsi if fv.rsi is not None else 50.0
    base = 50.0 + (rsi - 50.0) * 3.0
    if fv.macd_hist is not None:
        base += 10.0 if fv.macd_hist > 0 else -10.0
    return _clamp(base)


def _strength_score(fv: FeatureVector) -> float:
    adx = fv.adx if fv.adx is not None else 0.0
    return _clamp(adx * 2.0)  # ADX 0-50 -> 0-100


def _relative_strength_score(fv: FeatureVector) -> float:
    if fv.ema200 and fv.ema200 > 0 and fv.close:
        ratio = float(fv.close) / fv.ema200 - 1.0
        return _clamp(50.0 + ratio * 1000.0)
    return 50.0


def _risk_score(fv: FeatureVector) -> float:
    """Lower volatility (ATR/price) scores higher — capital preservation bias."""
    if fv.atr and fv.close and float(fv.close) > 0:
        atr_pct = fv.atr / float(fv.close)
        return _clamp(100.0 - atr_pct * 1000.0)
    return 50.0


COMPONENTS: dict[str, Callable[[FeatureVector], float]] = {
    "trend": _trend_score,
    "momentum": _momentum_score,
    "strength": _strength_score,
    "relative_strength": _relative_strength_score,
    "risk": _risk_score,
}


class RankingEngine(StubEngine):
    name = "ranking"

    async def rank(self, candidates: list[FeatureVector]) -> Result[list[RankingRead]]:
        if not candidates:
            return Result.insufficient(reason="no candidates to rank")

        scored: list[tuple[float, FeatureVector, dict[str, float]]] = []
        for fv in candidates:
            comps = {name: fn(fv) for name, fn in COMPONENTS.items()}
            score = sum(comps[name] * WEIGHTS[name] for name in WEIGHTS)
            scored.append((round(score, 2), fv, comps))

        scored.sort(key=lambda item: item[0], reverse=True)

        out = [
            RankingRead(
                symbol=fv.symbol,
                as_of=fv.as_of,
                score=score,
                rank=i + 1,
                components={k: round(v, 2) for k, v in comps.items()},
                trend_direction=fv.trend_direction(),
                partial=True,
            )
            for i, (score, fv, comps) in enumerate(scored[:TOP_N])
        ]
        return Result.success(out, n_ranked=len(out), top_score=out[0].score if out else 0)

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"weights={list(WEIGHTS)}")
