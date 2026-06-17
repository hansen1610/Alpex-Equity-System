"""Trade decision engine (PRD §15). ALL validations must pass before entry.

Available in Phase 3: trend (features), AI (consensus), risk (risk engine), and
data-tier governance. Volume / liquidity / market_breadth / sector are ``pending``
until their engines land; by default (PRD "all checks must pass") any pending check
blocks a TRADE. Set ``DECISION_REQUIRE_ALL_VALIDATIONS=false`` to treat pending as
pass for dev/demo.
"""

from __future__ import annotations

from app.core.config import get_settings
from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.providers.governance import max_decision_grade
from app.schemas.consensus import ConsensusOutcome
from app.schemas.decision import Decision
from app.schemas.features import FeatureVector

# PRD §15 validation checks.
ALL_VALIDATIONS = ("trend", "volume", "liquidity", "market_breadth", "sector", "risk", "ai")
PENDING_CHECKS = ("volume", "liquidity", "market_breadth", "sector")


class DecisionEngine(StubEngine):
    name = "decision"

    async def decide(
        self,
        *,
        symbol: str,
        features: FeatureVector,
        consensus: ConsensusOutcome,
        risk_unlocked: bool,
        data_tier: int,
    ) -> Result[Decision]:
        settings = get_settings()
        strict = settings.decision_require_all_validations
        validations: dict[str, str] = {}
        reasons: list[str] = []

        # ── trend (features must agree with the consensus direction) ──
        wants_long = consensus.direction == "BUY"
        wants_short = consensus.direction == "SELL"
        trend_ok = (wants_long and features.bullish) or (wants_short and features.bearish)
        validations["trend"] = "pass" if trend_ok else "fail"
        if not trend_ok:
            reasons.append(f"trend not aligned ({features.trend_direction()}) with {consensus.direction}")

        # ── AI (consensus must be actionable, not NO_TRADE) ──
        ai_ok = consensus.grade != "NO_TRADE" and consensus.direction in {"BUY", "SELL"}
        validations["ai"] = "pass" if ai_ok else "fail"
        if not ai_ok:
            reasons.append(f"consensus {consensus.grade}/{consensus.direction}")

        # ── risk gate ──
        validations["risk"] = "pass" if risk_unlocked else "fail"
        if not risk_unlocked:
            reasons.append("risk lock (TRADING_LOCK)")

        # ── pending checks (Phase 4+ engines) ──
        for check in PENDING_CHECKS:
            validations[check] = "pending"
        if strict:
            reasons.append("pending validations block TRADE (volume/liquidity/breadth/sector)")

        # ── governance: cap grade by data tier (Tier-3 -> WATCHLIST max) ──
        cap = max_decision_grade(_tier_enum(data_tier))
        grade = consensus.grade if _rank(consensus.grade) <= _rank(cap) else cap
        if grade != consensus.grade:
            reasons.append(f"governance cap {consensus.grade}->{grade} (tier {data_tier})")

        # ── final action: TRADE only if every check passes and grade is CANDIDATE ──
        failed = [c for c, s in validations.items() if s == "fail"]
        pending = strict and any(validations[c] == "pending" for c in PENDING_CHECKS)
        actionable = (
            not failed and not pending and grade == "CANDIDATE"
        )
        action = "TRADE" if actionable else "NO_TRADE"

        return Result.success(
            Decision(
                action=action,
                direction=consensus.direction,
                symbol=symbol,
                grade=grade,
                confidence=consensus.confidence,
                validations=validations,
                reasons=reasons,
                partial=bool(pending or any(s == "pending" for s in validations.values())),
            ),
            symbol=symbol,
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"validations={list(ALL_VALIDATIONS)}")


# ── helpers ──
def _rank(grade: str) -> int:
    return {"NO_TRADE": 0, "WATCHLIST": 1, "CANDIDATE": 2}.get(grade, 0)


def _tier_enum(value: int):
    from app.schemas.marketdata import DataTier

    for t in DataTier:
        if t.value == value:
            return t
    return DataTier.TIER4_INTEL
