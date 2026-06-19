"""Swing detection for Fibonacci (PRD §12A). Pure numpy.

A swing high/low is a local extremum with ``order`` bars on each side. Direction is
"up" when the most recent pivot is a low (uptrend pulling back from a high).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def _pivot_highs(arr: NDArray[np.float64], order: int) -> list[int]:
    return [i for i in range(order, len(arr) - order) if arr[i] == arr[i - order : i + order + 1].max()]


def _pivot_lows(arr: NDArray[np.float64], order: int) -> list[int]:
    return [i for i in range(order, len(arr) - order) if arr[i] == arr[i - order : i + order + 1].min()]


def detect_swings(
    highs: Sequence[float] | NDArray[np.float64],
    lows: Sequence[float] | NDArray[np.float64],
    order: int = 5,
) -> tuple[float, float, str] | None:
    """Return (swing_high_price, swing_low_price, direction) or None if not enough data."""
    h = np.asarray(highs, dtype=float)
    low = np.asarray(lows, dtype=float)
    if len(h) < 2 * order + 1:
        return None

    ph = _pivot_highs(h, order)
    pl = _pivot_lows(low, order)
    if not ph or not pl:
        # fall back to window extrema
        swing_high = float(h[-2 * order :].max())
        swing_low = float(low[-2 * order :].min())
        return swing_high, swing_low, "up"

    last_ph = ph[-1]
    last_pl = pl[-1]
    swing_high = float(h[last_ph])
    swing_low = float(low[last_pl])
    # direction: "up" if the low came after the high (uptrend, pulling back) — long-biased setup
    direction = "up" if last_pl > last_ph else "down"
    return swing_high, swing_low, direction
