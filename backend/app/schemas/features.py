"""Feature vector DTO (PRD §11). The contract produced by the features engine."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class FeatureVector(BaseModel):
    """Latest computed indicator values for one symbol. ``None`` = warm-up incomplete."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    as_of: datetime
    close: Decimal

    # Trend / momentum
    ema20: float | None
    ema50: float | None
    ema200: float | None
    rsi: float | None
    macd: float | None
    macd_signal: float | None
    macd_hist: float | None
    vwap: float | None

    # Volatility / strength
    atr: float | None
    adx: float | None
    plus_di: float | None
    minus_di: float | None
    trend_strength: float | None

    # Levels / structure
    support: float | None
    resistance: float | None
    market_structure: str | None  # HH_HL | LH_LL | mixed | neutral
    bullish: bool = False
    bearish: bool = False

    data_tier: int = 3

    def trend_direction(self) -> str:
        """Coarse trend label used by ranking/scoring."""
        if self.bullish:
            return "bullish"
        if self.bearish:
            return "bearish"
        return "neutral"
