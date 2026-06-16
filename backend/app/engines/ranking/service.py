"""Stock ranking engine (PRD §12). 0-100 final score; top 20, every 1 minute."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.result import Result
from app.engines._engine_base import StubEngine

# Sub-scores summed into the final 0-100 ranking (PRD §12).
SCORE_COMPONENTS = (
    "trend",
    "momentum",
    "volume",
    "liquidity",
    "relative_strength",
    "sector",
    "market_breadth",
    "risk",
    "ai_confidence",
)


@dataclass(frozen=True, slots=True)
class Ranking:
    symbol: str
    score: float  # 0-100
    components: dict[str, float]


class RankingEngine(StubEngine):
    name = "ranking"

    async def rank(self, candidates: list[dict]) -> Result[list[Ranking]]:
        """Return ranked candidates (top 20)."""
        raise NotImplementedError("ranking lands in Phase 2 (features engine dependency)")
