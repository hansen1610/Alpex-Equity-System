"""Unit tests for the NLP/news sentiment engine (PRD §21)."""

from __future__ import annotations

import pytest

from app.engines.nlp_news.lexicon import score_text, score_texts
from app.engines.nlp_news.service import NlpNewsEngine

pytestmark = pytest.mark.asyncio


def test_score_bullish_text():
    s = score_text("BBCA laba naik rekor, dividen melonjak — rally ahead")
    assert s["bullish"] > s["bearish"]
    assert s["neutral"] == 0.0
    assert s["confidence"] > 0


def test_score_bearish_text():
    s = score_text("Emiten anjlok, rugi besar, penurunan terus")
    assert s["bearish"] > s["bullish"]


def test_score_neutral_text():
    s = score_text("The company held its annual general meeting on Tuesday.")
    assert s["neutral"] == 100.0
    assert s["confidence"] == 0.0


def test_score_texts_aggregate():
    out = score_texts(
        [
            "laba naik, optimis",  # bullish
            "rugi, anjlok",  # bearish
            "nothing relevant here",  # neutral
        ]
    )
    assert out["bullish"] > 0
    assert out["bearish"] > 0
    assert out["neutral"] > 0  # one neutral item out of three


async def test_engine_analyze_and_insufficient():
    eng = NlpNewsEngine()
    out = await eng.analyze(["dividen naik", "penurunan"])
    assert out.ok
    assert out.data.bullish + out.data.bearish == 100.0  # both hit, neutral 0 at item level

    empty = await eng.analyze([])
    assert not empty.ok
    assert empty.status.value == "INSUFFICIENT_DATA"
