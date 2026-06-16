"""NLP & news engine (PRD §21). Sentiment scoring. CANNOT override risk controls."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.result import Result
from app.engines._engine_base import StubEngine


@dataclass(frozen=True, slots=True)
class Sentiment:
    bullish: float
    bearish: float
    neutral: float
    confidence: float


class NlpNewsEngine(StubEngine):
    name = "nlp_news"

    async def analyze(self, symbol: str) -> Result[Sentiment]:
        """Score news sentiment for a symbol. Phase 4+. Never influences risk gating."""
        raise NotImplementedError("NLP/news sentiment lands in Phase 4")
