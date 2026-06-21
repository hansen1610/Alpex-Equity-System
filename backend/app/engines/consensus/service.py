"""Consensus engine (PRD §14). Single-model decisions are prohibited; >=3 must agree.

Bands: confidence <75 NO_TRADE, 75-85 WATCHLIST, >85 CANDIDATE.
Tier governance (Tier-3 caps at WATCHLIST) is applied downstream by the decision
engine, not here — consensus stays tier-agnostic.
"""

from __future__ import annotations

from collections import Counter
from enum import Enum

from app.core.result import Result
from app.core.runtime_settings import get_effective_settings
from app.engines._engine_base import EngineHealth, StubEngine
from app.schemas.consensus import ConsensusOutcome, ModelVote


class _Grade(str, Enum):
    NO_TRADE = "NO_TRADE"
    WATCHLIST = "WATCHLIST"
    CANDIDATE = "CANDIDATE"


class ConsensusConfig:
    def __init__(self, *, min_models: int, no_trade_below: float, candidate_above: float) -> None:
        self.min_models = min_models
        self.no_trade_below = no_trade_below
        self.candidate_above = candidate_above

    @classmethod
    def from_settings(cls) -> ConsensusConfig:
        s = get_effective_settings()
        return cls(
            min_models=s.consensus_min_models,
            no_trade_below=s.consensus_threshold_no_trade,
            candidate_above=s.consensus_threshold_candidate,
        )


def _grade_for(confidence: float, cfg: ConsensusConfig) -> str:
    if confidence < cfg.no_trade_below:
        return _Grade.NO_TRADE.value
    if confidence <= cfg.candidate_above:
        return _Grade.WATCHLIST.value
    return _Grade.CANDIDATE.value


class ConsensusEngine(StubEngine):
    name = "consensus"

    def __init__(self, config: ConsensusConfig | None = None) -> None:
        self.config = config or ConsensusConfig.from_settings()

    async def evaluate(self, votes: list[ModelVote]) -> Result[ConsensusOutcome]:
        """Aggregate model votes into a consensus outcome (PRD §14)."""
        if len(votes) < self.config.min_models:
            return Result.no_trade(
                reason=f"fewer than {self.config.min_models} models voted",
                n_votes=len(votes),
            )

        tally = Counter(v.direction for v in votes)
        direction, agree = tally.most_common(1)[0]

        # A non-actionable majority (HOLD/NO_TRADE) or insufficient agreement -> NO_TRADE.
        if direction in {"HOLD", "NO_TRADE"}:
            return Result.success(
                ConsensusOutcome(
                    grade=_Grade.NO_TRADE.value,
                    direction=direction,
                    confidence=0.0,
                    agree=agree,
                    n_votes=len(votes),
                ),
                reason=f"majority {direction}",
            )
        if agree < self.config.min_models:
            return Result.success(
                ConsensusOutcome(
                    grade=_Grade.NO_TRADE.value,
                    direction=direction,
                    confidence=0.0,
                    agree=agree,
                    n_votes=len(votes),
                ),
                reason=f"only {agree} of {len(votes)} agree on {direction}",
            )

        agreeing = [v.confidence for v in votes if v.direction == direction]
        confidence = round(sum(agreeing) / len(agreeing), 2)
        grade = _grade_for(confidence, self.config)
        return Result.success(
            ConsensusOutcome(
                grade=grade,
                direction=direction,
                confidence=confidence,
                agree=agree,
                n_votes=len(votes),
            )
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(
            status="ok",
            detail=f"min_models={self.config.min_models} bands<{self.config.no_trade_below}/{self.config.candidate_above}",
        )
