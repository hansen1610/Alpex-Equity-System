"""AI prediction engine (PRD §13). Predicts direction, expected return/risk, confidence."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from app.core.result import Result
from app.engines._engine_base import StubEngine


class ModelType(str, Enum):
    XGB = "xgboost"
    LGBM = "lightgbm"
    RF = "random_forest"
    LSTM = "lstm"
    TRANSFORMER = "transformer"


class Direction(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    NO_TRADE = "NO_TRADE"


@dataclass(frozen=True, slots=True)
class Prediction:
    model: ModelType
    direction: Direction
    expected_return: float  # fraction, e.g. 0.03
    expected_risk: float  # fraction
    confidence: float  # 0-100


class PredictionEngine(StubEngine):
    name = "prediction"

    async def predict(self, symbol: str, features: dict) -> Result[Prediction]:
        """Run the registered models and return per-model predictions. Phase 5."""
        raise NotImplementedError("prediction models land in Phase 5 (install the 'ml' extra)")
