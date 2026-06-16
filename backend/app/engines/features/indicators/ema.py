"""Exponential / simple moving averages (PRD §11). Pure numpy."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def sma(values: list[float] | NDArray[np.float64], period: int) -> NDArray[np.float64]:
    """Simple moving average. Leading ``period-1`` values are NaN."""
    arr = np.asarray(values, dtype=float)
    if len(arr) < period:
        return np.full_like(arr, np.nan)
    cumsum = np.cumsum(np.insert(arr, 0, 0.0))
    out = (cumsum[period:] - cumsum[:-period]) / period
    return np.concatenate([np.full(period - 1, np.nan), out])


def ema(values: list[float] | NDArray[np.float64], period: int) -> NDArray[np.float64]:
    """Exponential moving average (seeded with first value)."""
    arr = np.asarray(values, dtype=float)
    if len(arr) == 0:
        return arr
    alpha = 2.0 / (period + 1.0)
    out = np.empty_like(arr)
    out[0] = arr[0]
    for i in range(1, len(arr)):
        out[i] = alpha * arr[i] + (1.0 - alpha) * out[i - 1]
    return out
