"""ATR + True Range (Wilder) (PRD §11). Pure numpy."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def true_range(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    close: Sequence[float] | NDArray[np.float64],
) -> NDArray[np.float64]:
    h = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)
    c = np.asarray(close, dtype=float)
    prev_c = np.concatenate(([c[0]], c[:-1]))
    return np.maximum.reduce([h - low, np.abs(h - prev_c), np.abs(low - prev_c)])


def atr(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    close: Sequence[float] | NDArray[np.float64],
    period: int = 14,
) -> NDArray[np.float64]:
    """Wilder ATR. Leading ``period`` values are NaN."""
    tr = true_range(high, low, close)
    out = np.full_like(tr, np.nan, dtype=float)
    if len(tr) < period:
        return out
    out[period - 1] = tr[:period].mean()
    for i in range(period, len(tr)):
        out[i] = (out[i - 1] * (period - 1) + tr[i]) / period
    return out
