"""Fibonacci setup DTOs (PRD §12A)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class FibSetup(BaseModel):
    """A Fibonacci retracement/extension setup with confidence score. NOT a standalone signal."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    direction: str  # LONG (short not supported in Phase IDX long-only)
    trend: str  # bullish | bearish | neutral
    structure: str  # HH_HL | LH_LL | mixed | neutral

    swing_high: float
    swing_low: float
    zone_ratio: float | None  # 0.382 | 0.5 | 0.618 (the buy zone)
    zone_price: float | None
    in_zone: bool  # current price inside the 38.2-61.8 retracement band

    entry: float
    stop_loss: float
    take_profit1: float
    take_profit2: float
    take_profit3: float
    risk_reward: float

    volume_state: str  # spike | above_avg | weak
    ai_confirmed: bool

    components: dict[str, float]  # sub-scores (PRD §12A weights)
    score: float  # 0-100
    rating: str  # very_strong | strong | moderate | ignore
    partial: bool = True  # until sector/breadth engines wired


class FibLearningReport(BaseModel):
    """§12B: historical performance of Fibonacci setups, per level."""

    model_config = ConfigDict(frozen=True)

    by_level: dict[str, dict]  # level_ratio -> {n, win_rate, avg_return}
    total_setups: int
    best_level: str | None
    worst_level: str | None
