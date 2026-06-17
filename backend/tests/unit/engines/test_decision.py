"""Unit tests for the decision engine (PRD §15)."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from app.core.config import get_settings
from app.engines.decision.service import DecisionEngine
from app.schemas.consensus import ConsensusOutcome
from app.schemas.features import FeatureVector


def _bullish_features() -> FeatureVector:
    return FeatureVector(
        symbol="BBCA", as_of=datetime.now(), close=Decimal("9000"),
        ema20=8900, ema50=8800, ema200=8500, rsi=60, macd=None, macd_signal=None,
        macd_hist=5, vwap=None, atr=80, adx=28, plus_di=30, minus_di=15,
        trend_strength=28, support=None, resistance=None,
        market_structure="HH_HL", bullish=True, bearish=False, data_tier=3,
    )


def _candidate(direction: str = "BUY", confidence: float = 90) -> ConsensusOutcome:
    return ConsensusOutcome(
        grade="CANDIDATE", direction=direction, confidence=confidence, agree=3, n_votes=3,
    )


async def test_tier3_candidate_capped_and_pending_blocks_trade():
    d = await DecisionEngine().decide(
        symbol="BBCA", features=_bullish_features(),
        consensus=_candidate(), risk_unlocked=True, data_tier=3,
    )
    assert d.ok
    # yfinance (tier 3) -> governance caps CANDIDATE to WATCHLIST; pending blocks TRADE
    assert d.data.action == "NO_TRADE"
    assert d.data.grade == "WATCHLIST"
    assert d.data.validations["trend"] == "pass"
    assert d.data.validations["ai"] == "pass"
    assert d.data.validations["volume"] == "pending"


async def test_strict_off_verified_tier_can_trade(monkeypatch):
    monkeypatch.setattr(get_settings(), "decision_require_all_validations", False)
    d = await DecisionEngine().decide(
        symbol="BBCA", features=_bullish_features(),
        consensus=_candidate(), risk_unlocked=True, data_tier=2,
    )
    assert d.ok and d.data.action == "TRADE" and d.data.grade == "CANDIDATE"


async def test_risk_lock_blocks_trade(monkeypatch):
    monkeypatch.setattr(get_settings(), "decision_require_all_validations", False)
    d = await DecisionEngine().decide(
        symbol="BBCA", features=_bullish_features(),
        consensus=_candidate(), risk_unlocked=False, data_tier=2,
    )
    assert d.ok and d.data.action == "NO_TRADE"
    assert d.data.validations["risk"] == "fail"


async def test_trend_misalignment_fails():
    # consensus BUY but features bearish
    bearish = _bullish_features().model_copy(update={"bullish": False, "bearish": True})
    d = await DecisionEngine().decide(
        symbol="BBCA", features=bearish,
        consensus=_candidate("BUY"), risk_unlocked=True, data_tier=2,
    )
    assert d.ok and d.data.validations["trend"] == "fail" and d.data.action == "NO_TRADE"
