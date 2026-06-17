"""Consensus DTOs (PRD §14)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ModelVote(BaseModel):
    """One model's vote feeding the consensus engine."""

    model_config = ConfigDict(frozen=True)

    model: str
    direction: str  # BUY | SELL | HOLD | NO_TRADE
    confidence: float  # 0-100


class ConsensusOutcome(BaseModel):
    """The consensus result for one symbol."""

    model_config = ConfigDict(frozen=True)

    grade: str  # NO_TRADE | WATCHLIST | CANDIDATE
    direction: str  # BUY | SELL | HOLD | NO_TRADE
    confidence: float  # 0-100 (mean of agreeing models)
    agree: int  # number of models agreeing on the direction
    n_votes: int
