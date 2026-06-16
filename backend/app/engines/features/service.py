"""Feature engineering engine (PRD §11). Generates technical indicators."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import StubEngine
from app.schemas.marketdata import OHLCVBar

# PRD §11 feature set. Each is (will be) backed by a pure function in ``indicators/``.
FEATURES = (
    "rsi", "macd", "ema20", "ema50", "ema200", "vwap", "atr", "adx",
    "volume_profile", "support_resistance", "market_structure", "trend_strength",
    "fib_retracement", "fib_extension", "breakout", "pullback",
)


class FeatureEngine(StubEngine):
    name = "features"

    async def compute(self, bars: list[OHLCVBar]) -> Result[dict]:
        """Compute the full feature vector for a bar series. Lands in Phase 2."""
        raise NotImplementedError("feature extraction lands in Phase 2")
