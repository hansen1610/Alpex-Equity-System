"""Prediction DTOs (PRD §13)."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class Prediction(BaseModel):
    """One model's prediction for a symbol."""

    model_config = ConfigDict(frozen=True)

    model: str  # xgboost | lightgbm | random_forest | lstm | transformer
    direction: str  # BUY | SELL | HOLD | NO_TRADE
    confidence: float  # 0-100
    expected_return: float  # fraction (training-derived class mean)
    expected_risk: float  # fraction (training-derived class std)


class TrainingReport(BaseModel):
    """Result of training the model ensemble."""

    model_config = ConfigDict(frozen=True)

    models: dict[str, dict]  # name -> {accuracy, n_train, n_test}
    n_samples: int
    classes: list[int]
    horizon: int
