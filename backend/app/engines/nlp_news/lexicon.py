"""Lightweight finance sentiment lexicon (PRD §21).

Pure, dependency-free scorer over a curated EN+ID (IDX) finance keyword list.
It scores ONLY the text it is given — never invents sentiment (PRD §8). Bullish
and bearish term hits drive the score; no hits => neutral, low confidence.
"""

from __future__ import annotations

import re

# English + Indonesian (IDX) finance terms.
BULLISH_WORDS: frozenset[str] = frozenset(
    {
        # EN
        "surge", "soar", "rally", "beat", "beats", "upgrade", "outperform", "profit",
        "dividend", "buyback", "growth", "record", "high", "rebound", "bullish",
        # ID
        "naik", "melonjak", "menguat", "untung", "laba", "dividen", "beli", "rekor", "surplus", "optimis", "kenaikan", "meroket",
    }
)
BEARISH_WORDS: frozenset[str] = frozenset(
    {
        # EN
        "plunge", "drop", "fall", "miss", "downgrade", "underperform", "loss", "losses",
        "debt", "default", "cut", "suspend", "bearish", "sell-off", "weak",
        # ID
        "turun", "anjlok", "melemah", "rugi", "kerugian", "jatuh", "penurunan",
        "pesimis", "tertekan", "jeblok",
    }
)


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z]+", text.lower())


def score_text(text: str) -> dict[str, float]:
    """Score one headline/body. Returns {bullish, bearish, neutral, confidence} (0-100)."""
    tokens = set(_tokenize(text))
    bull = len(tokens & BULLISH_WORDS)
    bear = len(tokens & BEARISH_WORDS)
    hits = bull + bear
    if hits == 0:
        return {"bullish": 0.0, "bearish": 0.0, "neutral": 100.0, "confidence": 0.0}
    return {
        "bullish": round(100.0 * bull / hits, 2),
        "bearish": round(100.0 * bear / hits, 2),
        "neutral": 0.0,
        "confidence": round(min(100.0, hits * 20.0), 2),
    }


def score_texts(texts: list[str]) -> dict[str, float]:
    """Aggregate sentiment across many texts (pool keyword hits)."""
    bull = bear = 0
    neutral_texts = 0
    for t in texts:
        s = score_text(t)
        if s["neutral"] >= 100.0:
            neutral_texts += 1
            continue
        # recover raw hit counts from the percentages
        total_hits = max(1, round(s["confidence"] / 20.0))
        bull += round(s["bullish"] / 100.0 * total_hits)
        bear += round(s["bearish"] / 100.0 * total_hits)
    hits = bull + bear
    if hits == 0:
        return {"bullish": 0.0, "bearish": 0.0, "neutral": 100.0, "confidence": 0.0}
    return {
        "bullish": round(100.0 * bull / hits, 2),
        "bearish": round(100.0 * bear / hits, 2),
        "neutral": round(100.0 * neutral_texts / len(texts), 2),
        "confidence": round(min(100.0, hits * 20.0 / max(1, len(texts) / 3)), 2),
    }
