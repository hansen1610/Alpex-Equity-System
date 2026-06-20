"""Sentiment endpoint (PRD §21). Scores provided news text. Cannot override risk."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from app.engines.nlp_news.service import NlpNewsEngine

router = APIRouter(prefix="/sentiment", tags=["nlp_news"])


class SentimentRequest(BaseModel):
    texts: list[str]


@router.post("")
async def sentiment(req: SentimentRequest) -> dict:
    """Score news headlines/bodies (EN+ID finance lexicon). Bullish/bearish/neutral/confidence."""
    out = await NlpNewsEngine().analyze(req.texts)
    if not out.ok:
        return {"status": out.status.value, "reason": out.reason}
    return {
        "bullish": out.data.bullish,
        "bearish": out.data.bearish,
        "neutral": out.data.neutral,
        "confidence": out.data.confidence,
        "n_items": len(req.texts),
    }
