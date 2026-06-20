"""NLP & news engine (PRD §21). Sentiment scoring of provided news text.

No news feed is wired, so there is no live per-symbol sentiment yet — the engine
scores text it is GIVEN (lexicon-based, EN+ID finance terms) and never invents
sentiment (PRD §8). Output feeds AI context only; **news cannot override risk
controls** (PRD §21) — that gate lives in the decision/risk engines.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.nlp_news.lexicon import score_texts


@dataclass(frozen=True, slots=True)
class Sentiment:
    bullish: float
    bearish: float
    neutral: float
    confidence: float


class NlpNewsEngine(StubEngine):
    name = "nlp_news"

    async def analyze(self, texts: list[str]) -> Result[Sentiment]:
        """Aggregate sentiment across news headlines/bodies. Empty -> INSUFFICIENT_DATA."""
        if not texts:
            return Result.insufficient(reason="no news text provided")
        s = score_texts(texts)
        return Result.success(
            Sentiment(
                bullish=s["bullish"],
                bearish=s["bearish"],
                neutral=s["neutral"],
                confidence=s["confidence"],
            ),
            n_items=len(texts),
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail="lexicon sentiment (EN+ID); news cannot override risk")
