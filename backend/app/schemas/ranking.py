"""Ranking DTO (PRD §12)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RankingRead(BaseModel):
    """A ranked stock produced by the ranking engine."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    as_of: datetime
    score: float  # 0-100
    rank: int
    components: dict[str, float]
    trend_direction: str  # bullish | bearish | neutral
    partial: bool = True  # True until volume/sector/breadth/AI components are wired
