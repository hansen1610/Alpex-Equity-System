"""MACD (PRD §11). Pure numpy."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from app.engines.features.indicators.ema import ema


def macd(
    closes: Sequence[float] | NDArray[np.float64],
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Return (macd_line, signal_line, histogram)."""
    c = np.asarray(closes, dtype=float)
    macd_line = ema(c, fast) - ema(c, slow)
    signal_line = ema(macd_line, signal)
    return macd_line, signal_line, macd_line - signal_line
