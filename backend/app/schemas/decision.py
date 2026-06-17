"""Decision DTOs (PRD §15)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.schemas.consensus import ConsensusOutcome
from app.schemas.prediction import Prediction


class Decision(BaseModel):
    """Final trade decision for one symbol."""

    model_config = ConfigDict(frozen=True)

    action: str  # TRADE | NO_TRADE
    direction: str  # BUY | SELL | HOLD | NO_TRADE
    symbol: str
    grade: str  # grade after governance cap (NO_TRADE | WATCHLIST | CANDIDATE)
    confidence: float
    validations: dict[str, str]  # check -> pass | fail | pending
    reasons: list[str]
    partial: bool = True  # True while some validations are still pending


class DecisionBundle(BaseModel):
    """Full Phase 3 pipeline output for one symbol."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    decision: Decision
    consensus: ConsensusOutcome
    predictions: list[Prediction]
