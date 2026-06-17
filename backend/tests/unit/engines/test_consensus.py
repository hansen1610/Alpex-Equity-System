"""Unit tests for the consensus engine (PRD §14)."""

from __future__ import annotations

from app.engines.consensus.service import ConsensusEngine
from app.schemas.consensus import ModelVote


async def _eval(votes):
    return await ConsensusEngine().evaluate(votes)


async def test_three_agree_high_confidence_is_candidate():
    votes = [
        ModelVote(model="xgb", direction="BUY", confidence=90),
        ModelVote(model="lgbm", direction="BUY", confidence=88),
        ModelVote(model="rf", direction="BUY", confidence=86),
    ]
    out = await _eval(votes)
    assert out.ok
    assert out.data.grade == "CANDIDATE"
    assert out.data.direction == "BUY"
    assert out.data.agree == 3


async def test_mid_confidence_is_watchlist():
    votes = [
        ModelVote(model="xgb", direction="BUY", confidence=80),
        ModelVote(model="lgbm", direction="BUY", confidence=80),
        ModelVote(model="rf", direction="BUY", confidence=80),
    ]
    out = await _eval(votes)
    assert out.ok and out.data.grade == "WATCHLIST"


async def test_disagreement_is_no_trade():
    votes = [
        ModelVote(model="xgb", direction="BUY", confidence=90),
        ModelVote(model="lgbm", direction="SELL", confidence=90),
        ModelVote(model="rf", direction="HOLD", confidence=90),
    ]
    out = await _eval(votes)
    assert out.ok and out.data.grade == "NO_TRADE"


async def test_fewer_than_min_models_is_no_trade():
    votes = [ModelVote(model="xgb", direction="BUY", confidence=99)]
    out = await _eval(votes)
    assert not out.ok
    assert out.status.value == "NO_TRADE"


async def test_low_confidence_agreement_is_no_trade():
    votes = [
        ModelVote(model="xgb", direction="BUY", confidence=60),
        ModelVote(model="lgbm", direction="BUY", confidence=60),
        ModelVote(model="rf", direction="BUY", confidence=60),
    ]
    out = await _eval(votes)
    assert out.ok and out.data.grade == "NO_TRADE"
