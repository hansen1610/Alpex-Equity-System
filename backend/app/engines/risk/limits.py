"""Risk envelope config + lock status (PRD §16).

This is FIRST-CLASS even in Phase 1: the limits are real and loaded from config,
so any engine can ask "am I allowed to trade?" before doing anything. Enforcement
against live portfolio state lands in later phases.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.core.config import Settings
from app.core.units import Percent


class LockStatus(str, Enum):
    UNLOCKED = "UNLOCKED"
    TRADING_LOCK = "TRADING_LOCK"  # PRD §16 — a hard limit was breached


@dataclass(frozen=True, slots=True)
class RiskLimits:
    """The PRD §16 envelope. Percent units, Decimal-backed."""

    per_trade_pct: Percent
    daily_loss_pct: Percent
    weekly_loss_pct: Percent
    max_drawdown_pct: Percent
    max_exposure_pct: Percent

    @classmethod
    def from_settings(cls, s: Settings) -> RiskLimits:
        return cls(
            per_trade_pct=Percent.of(s.risk_per_trade_pct),
            daily_loss_pct=Percent.of(s.risk_daily_loss_pct),
            weekly_loss_pct=Percent.of(s.risk_weekly_loss_pct),
            max_drawdown_pct=Percent.of(s.risk_max_drawdown_pct),
            max_exposure_pct=Percent.of(s.risk_max_exposure_pct),
        )

    def as_dict(self) -> dict[str, str]:
        return {
            "per_trade": str(self.per_trade_pct),
            "daily_loss": str(self.daily_loss_pct),
            "weekly_loss": str(self.weekly_loss_pct),
            "max_drawdown": str(self.max_drawdown_pct),
            "max_exposure": str(self.max_exposure_pct),
        }
