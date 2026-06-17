"""AI prediction engine (PRD §13). Trains and runs the XGB/LGBM/RF ensemble.

predict() returns one Prediction per trained model. LSTM/Transformer are stubs
(torch is installed but deep learning is deferred past Phase 3).
"""

from __future__ import annotations

from enum import Enum

import numpy as np

from app.core.logging import get_logger
from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.prediction import registry
from app.engines.prediction.features import build_dataset, fv_to_row
from app.engines.prediction.labels import CODE_TO_DIRECTION
from app.engines.prediction.training import MODEL_NAMES, train_models
from app.schemas.features import FeatureVector
from app.schemas.marketdata import OHLCVBar
from app.schemas.prediction import Prediction, TrainingReport

_log = get_logger(__name__)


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


class PredictionEngine(StubEngine):
    name = "prediction"

    async def train(
        self,
        symbols_bars: dict[str, list[OHLCVBar]],
        *,
        horizon: int = 5,
        threshold: float = 0.0,
    ) -> Result[TrainingReport]:
        """Train the ensemble on per-symbol bar series. Returns a training report."""
        x_parts, y_parts, fwd_parts = [], [], []
        for _symbol, bars in symbols_bars.items():
            if len(bars) < 250:
                continue
            x, y, fwd = build_dataset(bars, horizon=horizon, threshold=threshold)
            if x.size:
                x_parts.append(x)
                y_parts.append(y)
                fwd_parts.append(fwd)

        if not x_parts:
            return Result.insufficient(reason="no symbols had enough history to train")
        X = np.vstack(x_parts)
        y = np.concatenate(y_parts)
        fwd = np.concatenate(fwd_parts)

        try:
            report = train_models(X, y, fwd)
        except ValueError as exc:
            return Result.no_trade(reason=f"training rejected: {exc}")
        _log.info("prediction.trained", n_samples=len(X), models=list(report))

        meta = registry.load_meta() or {}
        return Result.success(
            TrainingReport(
                models=report,
                n_samples=len(X),
                classes=meta.get("classes", []),
                horizon=horizon,
            ),
            n_symbols=len(symbols_bars),
        )

    async def predict(self, fv: FeatureVector) -> Result[list[Prediction]]:
        """Run every trained model on a feature vector. No models -> INSUFFICIENT_DATA."""
        names = registry.list_trained()
        if not names:
            return Result.insufficient(reason="no trained models; call train first", symbol=fv.symbol)

        row = fv_to_row(fv)
        if row is None or not np.isfinite(row).all():
            return Result.insufficient(reason="feature vector incomplete for inference", symbol=fv.symbol)

        meta = registry.load_meta() or {}
        ret_mean = meta.get("class_return_mean", {})
        ret_std = meta.get("class_return_std", {})
        x = row.reshape(1, -1)

        out: list[Prediction] = []
        for name in names:
            clf = registry.load_model(name)
            code = int(clf.predict(x)[0])
            classes = list(clf.classes_)
            proba = clf.predict_proba(x)[0]
            confidence = round(float(proba[classes.index(code)]) * 100.0, 2)
            out.append(
                Prediction(
                    model=name,
                    direction=CODE_TO_DIRECTION.get(code, "HOLD"),
                    confidence=confidence,
                    expected_return=float(ret_mean.get(str(code), 0.0)),
                    expected_risk=float(ret_std.get(str(code), 0.0)),
                )
            )
        return Result.success(out, symbol=fv.symbol, models=len(out))

    async def healthcheck(self) -> EngineHealth:
        trained = registry.list_trained()
        return EngineHealth(
            status="ok" if trained else "stub",
            detail=f"trained models: {trained or list(MODEL_NAMES)} (stub)",
        )
