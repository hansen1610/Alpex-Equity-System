"""Prediction feature matrix (PRD §13).

The same column set is used for training (per-bar, from indicator arrays) and
inference (from a FeatureVector), so train/serve skew is impossible by construction.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from app.engines.features import indicators as ind
from app.schemas.features import FeatureVector
from app.schemas.marketdata import OHLCVBar

# Fixed order — shared between training and inference.
FEATURE_COLUMNS: tuple[str, ...] = (
    "price_vs_ema20",
    "price_vs_ema50",
    "price_vs_ema200",
    "rsi",
    "rsi_distance",
    "macd_hist",
    "adx",
    "atr_pct",
    "di_spread",
)

# Bars to drop for indicator warm-up (EMA200 dominant).
WARMUP = 210


def _safe(v: float | None) -> float:
    return float(v) if v is not None and np.isfinite(v) else float("nan")


def build_dataset(
    bars: list[OHLCVBar], *, horizon: int = 5, threshold: float = 0.0
) -> tuple[NDArray[np.float64], NDArray[np.int64], NDArray[np.float64]]:
    """Build (X, y, fwd_returns) from one symbol's bar series. y: 0=HOLD, 1=BUY, 2=SELL."""
    closes = np.array([float(b.close) for b in bars], dtype=float)
    highs = np.array([float(b.high) for b in bars], dtype=float)
    lows = np.array([float(b.low) for b in bars], dtype=float)
    n = closes.size
    if n < WARMUP + horizon + 10:
        return np.empty((0, len(FEATURE_COLUMNS))), np.empty(0, dtype=np.int64), np.empty(0, dtype=np.float64)

    ema20 = ind.ema(closes, 20)
    ema50 = ind.ema(closes, 50)
    ema200 = ind.ema(closes, 200)
    rsi = ind.rsi(closes, 14)
    macd_hist = ind.macd(closes)[2]
    adx_v, plus_di, minus_di = ind.adx(highs, lows, closes)
    atr_v = ind.atr(highs, lows, closes, 14)

    rows: list[list[float]] = []
    labels: list[int] = []
    fwds: list[float] = []
    for t in range(WARMUP, n - horizon):
        if not np.isfinite([ema20[t], ema50[t], ema200[t], rsi[t], adx_v[t], atr_v[t]]).all():
            continue
        rows.append([
            closes[t] / ema20[t] - 1.0,
            closes[t] / ema50[t] - 1.0,
            closes[t] / ema200[t] - 1.0,
            rsi[t],
            abs(rsi[t] - 50.0),
            macd_hist[t],
            adx_v[t],
            atr_v[t] / closes[t],
            plus_di[t] - minus_di[t],
        ])
        fwd = closes[t + horizon] / closes[t] - 1.0
        fwds.append(fwd)
        labels.append(1 if fwd > threshold else (2 if fwd < -threshold else 0))

    return np.array(rows, dtype=float), np.array(labels, dtype=np.int64), np.array(fwds, dtype=np.float64)


def fv_to_row(fv: FeatureVector) -> NDArray[np.float64] | None:
    """Convert a FeatureVector to a 1-D feature row, or None if inputs are incomplete."""
    if fv.ema200 is None or fv.atr is None or fv.close is None or fv.plus_di is None:
        return None
    close = float(fv.close)
    return np.array([
        close / _safe(fv.ema20) - 1.0 if fv.ema20 else float("nan"),
        close / _safe(fv.ema50) - 1.0 if fv.ema50 else float("nan"),
        close / float(fv.ema200) - 1.0,
        _safe(fv.rsi),
        abs(_safe(fv.rsi) - 50.0),
        _safe(fv.macd_hist),
        _safe(fv.adx),
        float(fv.atr) / close,
        _safe(fv.plus_di) - _safe(fv.minus_di),
    ], dtype=float)
