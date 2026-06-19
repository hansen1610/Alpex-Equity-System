"""Tests for PRD §15 validators + decision TRADE path (all 7 checks)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from app.core.config import get_settings
from app.engines.decision.service import DecisionEngine
from app.engines.decision.validators import (
    ValidationContext,
    validate_breadth,
    validate_liquidity,
    validate_sector,
    validate_volume,
)
from app.schemas.consensus import ConsensusOutcome
from app.schemas.features import FeatureVector
from app.schemas.marketdata import DataTier, Interval, OHLCVBar

pytestmark = pytest.mark.asyncio


def _bar(i: int, close: int = 8000, vol: int = 200_000) -> OHLCVBar:
    return OHLCVBar(
        ts=datetime(2024, 1, 1, tzinfo=UTC) + timedelta(days=i),
        symbol="X",
        open=Decimal(close), high=Decimal(close), low=Decimal(close), close=Decimal(close),
        volume=vol, granularity=Interval.D1, source="t", data_tier=DataTier.TIER3_RESEARCH,
    )


def test_validators_pass():
    bars = [_bar(i) for i in range(25)]
    bars[-1] = _bar(24, vol=300_000)  # last bar above average volume
    assert validate_volume(bars) == "pass"
    assert validate_liquidity(bars, 1_000_000_000) == "pass"  # 8000*200k = 1.6B
    assert validate_breadth(True) == "pass"
    assert validate_sector(True) == "pass"


def test_validators_fail_and_pending():
    thin = [_bar(i, vol=10) for i in range(25)]  # volume ok-ish but notional 8000*10=80k << 1B
    assert validate_liquidity(thin, 1_000_000_000) == "fail"
    assert validate_breadth(False) == "fail"
    assert validate_sector(False) == "fail"
    assert validate_breadth(None) == "pending"
    assert validate_sector(None) == "pending"
    assert validate_volume([_bar(0)]) == "pending"  # < 20 bars


async def test_decision_trades_when_all_validations_pass(monkeypatch):
    """A (the goal): with a full context, decision can TRADE in strict mode."""
    monkeypatch.setattr(get_settings(), "decision_require_all_validations", True)
    bars = [_bar(i) for i in range(25)]
    fv = FeatureVector(
        symbol="X", as_of=datetime.now(tz=UTC), close=Decimal("8000"),
        ema20=7900, ema50=7800, ema200=7500, rsi=60, macd=None, macd_signal=None, macd_hist=5,
        vwap=None, atr=80, adx=28, plus_di=30, minus_di=15, trend_strength=28,
        support=None, resistance=None, market_structure="HH_HL", bullish=True, bearish=False, data_tier=2,
    )
    consensus = ConsensusOutcome(grade="CANDIDATE", direction="BUY", confidence=90, agree=3, n_votes=3)
    ctx = ValidationContext(bars=bars, breadth_positive=True, sector_leading=True)
    d = await DecisionEngine().decide(
        symbol="X", features=fv, consensus=consensus, risk_unlocked=True, data_tier=2, ctx=ctx
    )
    assert d.ok
    assert d.data.action == "TRADE"
    assert all(v == "pass" for v in d.data.validations.values())
    assert d.data.partial is False
