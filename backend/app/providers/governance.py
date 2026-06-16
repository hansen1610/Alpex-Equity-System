"""Data-governance policy (PRD §6, §7).

Encodes the tier rules so the data edge cannot silently let low-trust data drive
auto-execution. yfinance is Tier 3 ("unverified"); a Tier-3-only signal caps at
WATCHLIST, never CANDIDATE, and never alone drives auto-execution.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from app.core.result import Result
from app.schemas.marketdata import DataTier

_TIER_NAME = {
    DataTier.TIER1_OFFICIAL: "official",
    DataTier.TIER2_MARKET: "market",
    DataTier.TIER3_RESEARCH: "research",
    DataTier.TIER4_INTEL: "intel",
}


def tier_name(tier: DataTier) -> str:
    return _TIER_NAME.get(tier, "unknown")


def is_verified(tier: DataTier) -> bool:
    """Tier 1 (official) and Tier 2 (market feed) are 'verified' enough for execution gating."""
    return tier.value <= DataTier.TIER2_MARKET.value


def can_drive_auto_execution(tier: DataTier) -> bool:
    """Tier-3+ data may NOT be the sole basis for an auto-execution decision."""
    return is_verified(tier)


def max_decision_grade(tier: DataTier) -> str:
    """Highest consensus grade a single-tier signal may reach.

    Matches PRD §14 bands: below 75 NO_TRADE, 75-85 WATCHLIST, >85 CANDIDATE.
    """
    return "CANDIDATE" if is_verified(tier) else "WATCHLIST"


def check_freshness(
    last_ts: datetime | None,
    *,
    now: datetime,
    max_age: timedelta,
) -> Result[None]:
    """Return WAIT when data is stale, INSUFFICIENT_DATA when missing entirely."""
    if last_ts is None:
        return Result.insufficient(reason="no data available for freshness check")
    age = now - last_ts
    if age > max_age:
        return Result.wait(
            reason="stale data",
            last_ts=str(last_ts),
            age_seconds=age.total_seconds(),
            max_age_seconds=max_age.total_seconds(),
        )
    return Result.success(None, last_ts=str(last_ts))
