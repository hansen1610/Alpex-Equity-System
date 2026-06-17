"""Train the prediction ensemble (PRD §13).

XGBoost / LightGBM / Random Forest are trained as 3-class classifiers (HOLD/BUY/SELL).
LSTM/Transformer stay stubs (torch is installed but DL is out of Phase 3 scope).
"""

from __future__ import annotations

import joblib
import numpy as np
from numpy.typing import NDArray
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

from app.engines.prediction import registry
from app.engines.prediction.features import FEATURE_COLUMNS

# Model name -> constructor (lazy import keeps `import app.main` cheap if ML extra absent).
MODEL_NAMES = ("xgboost", "lightgbm", "random_forest")


def _build_estimators() -> dict:
    from lightgbm import LGBMClassifier
    from sklearn.ensemble import RandomForestClassifier
    from xgboost import XGBClassifier

    return {
        "xgboost": XGBClassifier(n_estimators=200, max_depth=4, eval_metric="mlogloss"),
        "lightgbm": LGBMClassifier(n_estimators=200, max_depth=4, verbose=-1),
        "random_forest": RandomForestClassifier(n_estimators=200, max_depth=8, random_state=42),
    }


def _class_return_stats(
    y: NDArray[np.int64], fwd: NDArray[np.float64]
) -> tuple[dict[int, float], dict[int, float]]:
    """Mean/std of forward return per class — honest expected_return/risk at inference."""
    mean: dict[int, float] = {}
    std: dict[int, float] = {}
    for code in np.unique(y):
        mask = y == code
        rets = fwd[mask]
        mean[int(code)] = round(float(np.mean(rets)), 6)
        std[int(code)] = round(float(np.std(rets)), 6)
    return mean, std


def train_models(
    X: NDArray[np.float64],
    y: NDArray[np.int64],
    fwd: NDArray[np.float64],
) -> dict:
    """Train all estimators, persist weights + meta. Returns per-model report."""
    classes = sorted({int(c) for c in np.unique(y)})
    if len(classes) < 2:
        raise ValueError(f"need >=2 classes to train, got {classes}")

    counts = {c: int((y == c).sum()) for c in classes}
    stratify = y if min(counts.values()) >= 2 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=stratify
    )

    MODELS_DIR = registry.models_dir()
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    report: dict[str, dict] = {}
    for name, clf in _build_estimators().items():
        clf.fit(X_train, y_train)
        acc = accuracy_score(y_test, clf.predict(X_test))
        joblib.dump(clf, MODELS_DIR / f"{name}.joblib")
        report[name] = {
            "accuracy": round(float(acc), 4),
            "n_train": len(X_train),
            "n_test": len(X_test),
        }

    mean, std = _class_return_stats(y, fwd)
    registry.save_meta(
        {
            "feature_columns": list(FEATURE_COLUMNS),
            "classes": classes,
            "class_return_mean": mean,
            "class_return_std": std,
        }
    )
    return report
