"""Unit tests for the risk engine gate (PRD §16)."""

from __future__ import annotations

from app.core.units import Percent
from app.engines.risk.limits import LockStatus
from app.engines.risk.service import RiskEngine, RiskSnapshot


async def test_unlocked_without_snapshot():
    res = await RiskEngine().can_trade(None)
    assert res.ok and res.data is LockStatus.UNLOCKED


async def test_daily_loss_breach_locks():
    snap = RiskSnapshot(
        daily_loss_pct=Percent.of(3.0),  # exceeds 2.0 default
        weekly_loss_pct=Percent.of(0.0),
        drawdown_pct=Percent.of(0.0),
        exposure_pct=Percent.of(0.0),
    )
    res = await RiskEngine().can_trade(snap)
    assert not res.ok
    assert res.status.value == "TRADING_LOCK"
    assert res.details.get("limit") == "daily_loss"


async def test_within_limits_unlocked():
    snap = RiskSnapshot(
        daily_loss_pct=Percent.of(1.0),
        weekly_loss_pct=Percent.of(2.0),
        drawdown_pct=Percent.of(5.0),
        exposure_pct=Percent.of(10.0),
    )
    res = await RiskEngine().can_trade(snap)
    assert res.ok


def test_limits_from_settings():
    from app.core.config import get_settings
    from app.engines.risk.limits import RiskLimits

    limits = RiskLimits.from_settings(get_settings())
    d = limits.as_dict()
    assert "per_trade" in d and "max_drawdown" in d
