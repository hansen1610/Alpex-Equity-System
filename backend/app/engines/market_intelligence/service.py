"""Market intelligence engine (PRD §9). Index trend, breadth, sector rotation, foreign flow."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import StubEngine

INDEX_UNIVERSE = ("IHSG", "LQ45", "IDX80")
SECTORS = (
    "banking", "energy", "coal", "nickel", "technology", "consumer", "healthcare", "property",
)


class MarketIntelligenceEngine(StubEngine):
    name = "market_intelligence"

    async def assess(self) -> Result[dict]:
        """Return index trends, breadth, sector rotation, foreign flow. Phase 2+."""
        raise NotImplementedError("market intelligence lands in Phase 2")
