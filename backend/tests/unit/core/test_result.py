"""Unit tests for the anti-hallucination Result spine."""

from __future__ import annotations

import pytest

from app.core.result import Result, ResultStatus


def test_ok_is_tradeable():
    r = Result.success(42)
    assert r.ok and r.tradeable and bool(r)
    assert r.data == 42


@pytest.mark.parametrize(
    "factory",
    [Result.no_trade, Result.wait, Result.insufficient, Result.conflict, Result.locked],
)
def test_non_ok_blocks_trade(factory):
    r = factory(reason="x")
    assert not r.ok
    assert not r.tradeable
    assert not bool(r)


def test_blocker_classification():
    assert ResultStatus.INSUFFICIENT_DATA.is_blocker
    assert ResultStatus.DATA_CONFLICT.is_blocker
    assert ResultStatus.TRADING_LOCK.is_blocker
    assert not ResultStatus.WAIT.is_blocker
    assert not ResultStatus.NO_TRADE.is_blocker
