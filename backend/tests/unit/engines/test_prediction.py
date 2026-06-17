"""Unit tests for the prediction engine (PRD §13). Trains on synthetic data."""

from __future__ import annotations

from datetime import UTC, timedelta
from decimal import Decimal

import numpy as np

from app.engines.features.service import FeatureEngine
from app.engines.prediction import registry
from app.engines.prediction.service import PredictionEngine
from app.schemas.marketdata import DataTier, Interval, OHLCVBar


def _bars(seed: int, n: int = 320, drift: float = 0.0):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(drift, 0.02, n)))
    from datetime import datetime

    start = datetime(2024, 1, 1, tzinfo=UTC)
    return [
        OHLCVBar(
            ts=start + timedelta(days=i),
            symbol=f"S{seed}",
            open=Decimal(str(round(c, 4))),
            high=Decimal(str(round(c * 1.01, 4))),
            low=Decimal(str(round(c * 0.99, 4))),
            close=Decimal(str(round(c, 4))),
            volume=int(rng.integers(1e6, 1e7)),
            granularity=Interval.D1,
            source="syn",
            data_tier=DataTier.TIER3_RESEARCH,
        )
        for i, c in enumerate(close)
    ]


async def test_train_then_predict(tmp_path):
    registry.set_models_dir(tmp_path)
    try:
        eng = PredictionEngine()
        symbols = {f"S{i}": _bars(i, drift=(0.001 if i % 2 == 0 else -0.001)) for i in range(6)}
        tr = await eng.train(symbols, horizon=5, threshold=0.01)
        assert tr.ok, tr.reason
        assert set(tr.data.models) == {"xgboost", "lightgbm", "random_forest"}
        assert tr.data.n_samples > 0

        fv = await FeatureEngine().compute(_bars(99, drift=0.002))
        assert fv.ok
        out = await eng.predict(fv.data)
        assert out.ok, out.reason
        assert len(out.data) == 3
        for p in out.data:
            assert p.direction in {"BUY", "SELL", "HOLD"}
            assert 0.0 <= p.confidence <= 100.0
    finally:
        registry.set_models_dir(registry._DEFAULT)


async def test_predict_without_models_is_insufficient(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    registry.set_models_dir(empty)
    try:
        from datetime import datetime

        from app.schemas.features import FeatureVector

        fv = FeatureVector(
            symbol="X", as_of=datetime.now(), close=Decimal("100"),
            ema20=99, ema50=98, ema200=95, rsi=55, macd=None, macd_signal=None,
            macd_hist=1, vwap=None, atr=2, adx=20, plus_di=25, minus_di=20,
            trend_strength=20, support=None, resistance=None,
            market_structure="neutral", bullish=False, bearish=False, data_tier=3,
        )
        out = await PredictionEngine().predict(fv)
        assert not out.ok
        assert out.status.value == "INSUFFICIENT_DATA"
    finally:
        registry.set_models_dir(registry._DEFAULT)
