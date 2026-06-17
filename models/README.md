# Trained models

This directory holds trained prediction-model weights (`*.joblib`) and `meta.json`
written by `app.engines.prediction`. It is **gitignored** — weights are local-only
and machine-specific. Train on demand via `POST /api/v1/predict/train`.

LSTM/Transformer weights are not produced in Phase 3 (deep learning is deferred);
the XGBoost/LightGBM/Random Forest ensemble is the active model set.
