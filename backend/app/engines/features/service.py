"""Feature engineering engine (PRD §11). Computes the full indicator vector for a bar series."""

from __future__ import annotations

import numpy as np

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.features import indicators as ind
from app.schemas.features import FeatureVector
from app.schemas.marketdata import OHLCVBar

# PRD §11 feature set.
FEATURES = (
    "ema20", "ema50", "ema200", "rsi", "macd", "macd_signal", "macd_hist",
    "vwap", "atr", "adx", "plus_di", "minus_di", "support", "resistance",
    "market_structure", "trend_strength",
)

# Need >=200 bars for EMA200 warm-up; allow fewer but degrade gracefully.
MIN_BARS = 60


def _last(arr: np.ndarray) -> float | None:
    """Return the last finite value of an array, else None (warm-up incomplete)."""
    if arr is None or len(arr) == 0:
        return None
    v = float(arr[-1])
    return None if not np.isfinite(v) else v


class FeatureEngine(StubEngine):
    name = "features"

    async def compute(self, bars: list[OHLCVBar]) -> Result[FeatureVector]:
        """Compute the latest feature vector from a bar series (oldest -> newest)."""
        if len(bars) < MIN_BARS:
            return Result.insufficient(
                reason=f"need >= {MIN_BARS} bars, got {len(bars)}",
                symbol=bars[-1].symbol if bars else "?",
            )

        last = bars[-1]
        closes = np.array([float(b.close) for b in bars], dtype=float)
        highs = np.array([float(b.high) for b in bars], dtype=float)
        lows = np.array([float(b.low) for b in bars], dtype=float)
        vols = np.array([float(b.volume) for b in bars], dtype=float)

        ema20 = ind.ema(closes, 20)
        ema50 = ind.ema(closes, 50)
        ema200 = ind.ema(closes, 200)
        macd_line, macd_signal, macd_hist = ind.macd(closes)
        adx_v, plus_di, minus_di = ind.adx(highs, lows, closes)
        support, resistance = ind.support_resistance(highs, lows, 20)
        structure = ind.market_structure(highs, lows, 5)

        fv = FeatureVector(
            symbol=last.symbol,
            as_of=last.ts,
            close=last.close,
            ema20=_last(ema20),
            ema50=_last(ema50),
            ema200=_last(ema200),
            rsi=_last(ind.rsi(closes, 14)),
            macd=_last(macd_line),
            macd_signal=_last(macd_signal),
            macd_hist=_last(macd_hist),
            vwap=_last(ind.vwap(highs, lows, closes, vols)),
            atr=_last(ind.atr(highs, lows, closes, 14)),
            adx=_last(adx_v),
            plus_di=_last(plus_di),
            minus_di=_last(minus_di),
            support=_last(support),
            resistance=_last(resistance),
            market_structure=structure["structure"],
            bullish=bool(structure["bullish"]),
            bearish=bool(structure["bearish"]),
            trend_strength=_last(adx_v),  # ADX is the canonical trend-strength measure
            data_tier=int(last.data_tier),
        )
        return Result.success(fv, symbol=last.symbol, n_bars=len(bars))

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"{len(FEATURES)} indicators")
