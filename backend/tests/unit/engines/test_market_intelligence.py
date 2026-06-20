"""Unit tests for the market intelligence engine (PRD §9)."""

from __future__ import annotations

from app.engines.market_intelligence.service import assess_from_rows


def test_assess_empty():
    assert assess_from_rows([]) == {}


def test_assess_breadth_and_rotation():
    rows = [
        {"trend": "bullish", "score": 80.0, "sector": "banking"},
        {"trend": "bullish", "score": 70.0, "sector": "banking"},
        {"trend": "bearish", "score": 40.0, "sector": "energy"},
        {"trend": "neutral", "score": 55.0, "sector": "energy"},
        {"trend": "bullish", "score": 85.0, "sector": "consumer"},
    ]
    out = assess_from_rows(rows)
    assert out["breadth"]["advancers"] == 3
    assert out["breadth"]["decliners"] == 1
    assert out["breadth"]["neutral"] == 1
    assert out["breadth"]["bullish_pct"] == 60.0
    assert out["index_trend"] == "bullish"
    # sector rotation sorted by avg_score desc; consumer (85) > banking (75) > energy (47.5)
    assert out["sector_rotation"][0]["sector"] == "consumer"
    assert out["sector_rotation"][1]["sector"] == "banking"
    # foreign flow honestly absent
    assert out["foreign_flow"] is None
    assert out["broker_activity"] is None
    assert out["institutional"] is None
    assert out["partial"] is True


def test_assess_bearish_index():
    rows = [
        {"trend": "bearish", "score": 40.0, "sector": "banking"},
        {"trend": "bearish", "score": 35.0, "sector": "energy"},
        {"trend": "bullish", "score": 70.0, "sector": "consumer"},
    ]
    out = assess_from_rows(rows)
    assert out["index_trend"] == "bearish"
    assert out["breadth"]["decliners"] == 2
