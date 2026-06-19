"""Unit tests for the sizing engine (PRD §17). Pure — no DB."""

from __future__ import annotations

from decimal import Decimal

from app.core.units import Money, Percent
from app.engines.sizing.service import MIN_RR, SizingEngine, risk_reward


def test_risk_reward_ratio():
    # reward 30 / risk 10 = 3.00
    rr = risk_reward(Money.of(100), Money.of(90), Money.of(130))
    assert rr == Decimal("3.00")


def test_risk_reward_zero_when_invalid():
    assert risk_reward(Money.of(100), Money.of(100), Money.of(130)) == Decimal("0")


async def test_compute_good_rr_returns_plan():
    res = await SizingEngine().compute(
        Money.of(100_000_000), Money.of(10000), Money.of(9800), Money.of(10600), Percent.of(0.5)
    )
    assert res.ok, res.reason
    assert res.data.risk_reward >= MIN_RR
    assert res.data.shares > 0
    # risk_amount 0.5% of 100M = 500k; per-share risk 200 -> 2500 shares
    assert res.data.shares == Decimal("2500")


async def test_compute_rejects_low_rr():
    # RR = 100/100 = 1.0 < MIN_RR(2)
    res = await SizingEngine().compute(
        Money.of(100_000_000), Money.of(10000), Money.of(9900), Money.of(10100), Percent.of(0.5)
    )
    assert not res.ok
    assert res.status.value == "NO_TRADE"


async def test_compute_rejects_zero_risk_distance():
    res = await SizingEngine().compute(
        Money.of(100_000_000), Money.of(10000), Money.of(10000), Money.of(10600), Percent.of(0.5)
    )
    assert not res.ok
