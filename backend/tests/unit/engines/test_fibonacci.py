"""Unit tests for the Fibonacci engine (PRD §12A/§12B)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import numpy as np
import pytest

from app.engines.fibonacci import levels
from app.engines.fibonacci.learning import FibLearningEngine, aggregate
from app.engines.fibonacci.service import FibonacciEngine
from app.engines.fibonacci.swings import detect_swings
from app.schemas.marketdata import DataTier, Interval, OHLCVBar

pytestmark = pytest.mark.asyncio


def _bars(close: np.ndarray, symbol: str = "TEST") -> list[OHLCVBar]:
    base = datetime(2024, 1, 1, tzinfo=UTC)
    out = []
    for i, c in enumerate(close):
        out.append(
            OHLCVBar(
                ts=base + timedelta(days=i),
                symbol=symbol,
                open=Decimal(str(round(c, 4))),
                high=Decimal(str(round(c * 1.004, 4))),
                low=Decimal(str(round(c * 0.996, 4))),
                close=Decimal(str(round(c, 4))),
                volume=int(1_000_000 + (i % 5) * 200_000),  # last bar slightly above avg
                granularity=Interval.D1,
                source="syn",
                data_tier=DataTier.TIER3_RESEARCH,
            )
        )
    return out


def _uptrend_retracement() -> np.ndarray:
    a = np.linspace(110, 100, 10)  # decline to swing low
    b = np.linspace(100, 125, 40)  # rise to swing high
    c = np.linspace(125, 114, 30)  # pullback into the 38.2-61.8 zone
    return np.concatenate([a, b, c])


def test_level_math():
    sh, sl = Decimal("125"), Decimal("100")
    # 50% retracement: 125 - 25*0.5 = 112.5
    assert levels.retracement_price(sh, sl, Decimal("0.500")) == Decimal("112.5")
    # 127.2% extension: 100 + 25*1.272 = 131.8
    assert levels.extension_price(sh, sl, Decimal("1.272")) == Decimal("131.800")


def test_detect_swings():
    closes = _uptrend_retracement()
    highs = closes * 1.004
    lows = closes * 0.996
    swings = detect_swings(highs, lows, order=5)
    assert swings is not None
    sh, sl, _dir = swings
    assert sh > sl
    assert 124 <= sh <= 126  # ~peak
    assert 99 <= sl <= 101  # ~low


async def test_analyze_bullish_in_zone():
    bars = _bars(_uptrend_retracement())
    out = await FibonacciEngine().analyze(
        bars, adx=30.0, ema_stack_bullish=True, market_structure="HH_HL", ai_direction="BUY"
    )
    assert out.ok, out.reason
    s = out.data
    assert s.direction == "LONG"
    assert s.swing_high > s.swing_low
    assert s.in_zone is True
    assert s.stop_loss < s.entry < s.take_profit1
    assert s.risk_reward > 0
    assert 0.0 <= s.score <= 100.0
    assert s.rating in {"very_strong", "strong", "moderate", "ignore"}
    # strong context (trend+structure+AI all bullish) -> not ignore
    assert s.rating != "ignore"
    assert s.components["market_structure"] == 20.0
    assert s.components["ai_forecast"] == 10.0


async def test_analyze_weak_context_scores_low():
    bars = _bars(_uptrend_retracement())
    out = await FibonacciEngine().analyze(
        bars, adx=10.0, ema_stack_bullish=False, market_structure="LH_LL", ai_direction="SELL"
    )
    assert out.ok
    assert out.data.components["market_structure"] == 0.0
    assert out.data.score < 50


async def test_analyze_insufficient_bars():
    out = await FibonacciEngine().analyze(_bars(np.linspace(100, 110, 10)))
    assert not out.ok
    assert out.status.value == "INSUFFICIENT_DATA"


def test_learning_aggregate():
    outcomes = [
        {"level": "0.500", "return": 0.03},
        {"level": "0.500", "return": -0.01},
        {"level": "0.618", "return": 0.05},
        {"level": "0.618", "return": 0.02},
    ]
    report = aggregate(outcomes)
    assert report["0.500"]["win_rate"] == 50.0
    assert report["0.618"]["win_rate"] == 100.0


async def test_learning_engine_report():
    outcomes = [
        {"level": "0.382", "return": -0.02},
        {"level": "0.618", "return": 0.04},
        {"level": "0.618", "return": 0.03},
    ]
    out = await FibLearningEngine().evaluate(outcomes)
    assert out.ok
    assert out.data.best_level == "0.618"
    assert out.data.worst_level == "0.382"
    assert out.data.total_setups == 3
