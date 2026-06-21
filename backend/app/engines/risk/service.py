"""Risk engine service (PRD §16 — highest-priority module).

Phase 1: exposes the configured :class:`RiskLimits` and a ``can_trade`` gate that
returns a ``TRADING_LOCK`` ``Result`` when any envelope is breached. Live P/L
inputs wire in during later phases (portfolio + execution).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from app.core.result import Result
from app.core.runtime_settings import get_effective_settings
from app.core.units import Percent
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.risk.limits import LockStatus, RiskLimits


@dataclass(frozen=True, slots=True)
class RiskSnapshot:
    """Current portfolio risk state (populated by the portfolio engine later)."""

    daily_loss_pct: Percent
    weekly_loss_pct: Percent
    drawdown_pct: Percent
    exposure_pct: Percent


class RiskEngine(StubEngine):
    name = "risk"

    def __init__(self, limits: RiskLimits | None = None) -> None:
        self.limits = limits or RiskLimits.from_settings(get_effective_settings())

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"limits loaded: {self.limits.as_dict()}")

    async def can_trade(self, snapshot: RiskSnapshot | None = None) -> Result[LockStatus]:
        """Gate the whole system. No snapshot yet → unlocked but conservative (Phase 1)."""
        if snapshot is None:
            return Result.success(LockStatus.UNLOCKED, detail="no live snapshot; defaults unlocked")

        checks = [
            ("daily_loss", snapshot.daily_loss_pct.value, self.limits.daily_loss_pct.value),
            ("weekly_loss", snapshot.weekly_loss_pct.value, self.limits.weekly_loss_pct.value),
            ("drawdown", snapshot.drawdown_pct.value, self.limits.max_drawdown_pct.value),
            ("exposure", snapshot.exposure_pct.value, self.limits.max_exposure_pct.value),
        ]
        for label, value, threshold in checks:
            if Decimal(value) > Decimal(threshold):
                return Result.locked(
                    reason=f"{label} {value}% exceeds {threshold}%",
                    limit=label,
                    lock=LockStatus.TRADING_LOCK.value,
                )
        return Result.success(LockStatus.UNLOCKED)

    async def healthcheck_status(self) -> LockStatus:
        # Convenience for dashboards.
        return LockStatus.UNLOCKED
