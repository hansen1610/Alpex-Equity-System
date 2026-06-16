"""Market structure: swing pivots -> HH/HL (bullish) vs LH/LL (bearish) (PRD §11)."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def _pivots(arr: NDArray[np.float64], order: int) -> list[int]:
    """Indices of local maxima with ``order`` bars on each side."""
    pivots: list[int] = []
    for i in range(order, len(arr) - order):
        window = arr[i - order : i + order + 1]
        if arr[i] == window.max() and arr[i] != np.nan:
            pivots.append(i)
    return pivots


def _pivots_low(arr: NDArray[np.float64], order: int) -> list[int]:
    pivots: list[int] = []
    for i in range(order, len(arr) - order):
        window = arr[i - order : i + order + 1]
        if arr[i] == window.min():
            pivots.append(i)
    return pivots


def market_structure(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    order: int = 5,
) -> dict[str, object]:
    """Classify the most recent swing structure.

    Returns ``{structure, bullish, bearish, last_swing_high, last_swing_low}``.
    ``structure`` ∈ {``HH_HL`` (bullish), ``LH_LL`` (bearish), ``mixed``, ``neutral``}.
    """
    h = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)

    swing_highs = _pivots(h, order)
    swing_lows = _pivots_low(low, order)

    structure = "neutral"
    if len(swing_highs) >= 2 and len(swing_lows) >= 2:
        higher_high = h[swing_highs[-1]] > h[swing_highs[-2]]
        higher_low = low[swing_lows[-1]] > low[swing_lows[-2]]
        if higher_high and higher_low:
            structure = "HH_HL"
        elif not higher_high and not higher_low:
            structure = "LH_LL"
        else:
            structure = "mixed"

    last_high = float(h[swing_highs[-1]]) if swing_highs else float(h[-1])
    last_low = float(low[swing_lows[-1]]) if swing_lows else float(low[-1])

    return {
        "structure": structure,
        "bullish": structure == "HH_HL",
        "bearish": structure == "LH_LL",
        "last_swing_high": last_high,
        "last_swing_low": last_low,
    }
