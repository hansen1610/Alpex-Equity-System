"""Relative Strength Index (PRD §11). Wilder's smoothing. Pure numpy."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def rsi(closes: list[float] | NDArray[np.float64], period: int = 14) -> NDArray[np.float64]:
    """RSI(14) by default. Leading ``period`` values are NaN."""
    arr = np.asarray(closes, dtype=float)
    out = np.full_like(arr, np.nan)
    if len(arr) <= period:
        return out

    delta = np.diff(arr)
    gain = np.where(delta > 0, delta, 0.0)
    loss = np.where(delta < 0, -delta, 0.0)

    avg_gain = float(np.mean(gain[:period]))
    avg_loss = float(np.mean(loss[:period]))

    for i in range(period, len(arr)):
        avg_gain = (avg_gain * (period - 1) + gain[i - 1]) / period
        avg_loss = (avg_loss * (period - 1) + loss[i - 1]) / period
        rs = avg_gain / avg_loss if avg_loss != 0 else np.inf
        out[i] = 100.0 - 100.0 / (1.0 + rs)
    return out
