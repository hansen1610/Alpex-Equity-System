"""Support / Resistance via rolling min/max (PRD §11). Pure numpy."""

from __future__ import annotations

from collections.abc import Callable, Sequence

import numpy as np
from numpy.typing import NDArray


def _rolling(
    arr: NDArray[np.float64], period: int, fn: Callable[[NDArray[np.float64]], float]
) -> NDArray[np.float64]:
    out = np.full_like(arr, np.nan, dtype=float)
    if len(arr) < period:
        return out
    for i in range(period - 1, len(arr)):
        out[i] = fn(arr[i - period + 1 : i + 1])
    return out


def support_resistance(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    period: int = 20,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Return (support, resistance) — rolling min of lows / max of highs."""
    h = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)
    return _rolling(low, period, np.min), _rolling(h, period, np.max)
