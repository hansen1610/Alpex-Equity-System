"""VWAP (PRD §11). Cumulative volume-weighted average price. Pure numpy."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def vwap(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    close: Sequence[float] | NDArray[np.float64],
    volume: Sequence[float] | NDArray[np.float64],
) -> NDArray[np.float64]:
    h = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)
    c = np.asarray(close, dtype=float)
    v = np.asarray(volume, dtype=float)
    typical = (h + low + c) / 3.0
    cum_pv = np.cumsum(typical * v)
    cum_v = np.cumsum(v)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(cum_v != 0, cum_pv / cum_v, typical)
