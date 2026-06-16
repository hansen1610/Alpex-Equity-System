"""Consensus engine (PRD §14). Single-model decisions are prohibited; >=3 must agree."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.core.config import get_settings
from app.core.result import Result
from app.engines._engine_base import StubEngine


class Grade(str, Enum):
    NO_TRADE = "NO_TRADE"  # < 75
    WATCHLIST = "WATCHLIST"  # 75-85
    CANDIDATE = "CANDIDATE"  # > 85


@dataclass(frozen=True, slots=True)
class ConsensusConfig:
    min_models: int
    no_trade_below: float
    candidate_above: float

    @classmethod
    def from_settings(cls):
        s = get_settings()
        return cls(
            min_models=s.consensus_min_models,
            no_trade_below=s.consensus_threshold_no_trade,
            candidate_above=s.consensus_threshold_candidate,
        )


@dataclass(frozen=True, slots=True)
class ModelVote:
    model: str
    direction: str  # BUY | SELL | HOLD | NO_TRADE
    confidence: float  # 0-100


class ConsensusEngine(StubEngine):
    name = "consensus"

    def __init__(self, config: ConsensusConfig | None = None) -> None:
        self.config = config or ConsensusConfig.from_settings()

    async def evaluate(self, votes: list[ModelVote]) -> Result[Grade]:
        """Aggregate model votes into a grade. Returns NO_TRADE when <min_models agree."""
        raise NotImplementedError("consensus aggregation lands in Phase 3 with the prediction engine")
