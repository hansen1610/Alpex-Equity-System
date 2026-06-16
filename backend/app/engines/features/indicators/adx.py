"""ADX / +DI / -DI (Wilder) (PRD §11). Pure numpy."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

from app.engines.features.indicators.atr import true_range


def _wilder(values: NDArray[np.float64], period: int) -> NDArray[np.float64]:
    """Wilder smoothed average, NaN-aware: seed at the first full non-NaN window."""
    values = np.asarray(values, dtype=float)
    out = np.full_like(values, np.nan, dtype=float)
    n = len(values)
    if n < period:
        return out
    valid = ~np.isnan(values)
    # First index i whose trailing `period` values are all non-NaN.
    seed = -1
    for i in range(period - 1, n):
        if valid[i - period + 1 : i + 1].all():
            seed = i
            break
    if seed < 0:
        return out
    out[seed] = values[seed - period + 1 : seed + 1].mean()
    for i in range(seed + 1, n):
        if np.isnan(values[i]):
            continue
        out[i] = (out[i - 1] * (period - 1) + values[i]) / period
    return out


def adx(
    high: Sequence[float] | NDArray[np.float64],
    low: Sequence[float] | NDArray[np.float64],
    close: Sequence[float] | NDArray[np.float64],
    period: int = 14,
) -> tuple[NDArray[np.float64], NDArray[np.float64], NDArray[np.float64]]:
    """Return (adx, plus_di, minus_di). Needs ~2*period bars to warm up ADX."""
    h = np.asarray(high, dtype=float)
    low = np.asarray(low, dtype=float)
    c = np.asarray(close, dtype=float)
    if len(h) < 2:
        nan = np.full_like(h, np.nan, dtype=float)
        return nan, nan, nan

    up = np.concatenate(([0.0], np.diff(h)))
    down = np.concatenate(([0.0], -np.diff(low)))
    plus_dm = np.where((up > down) & (up > 0), up, 0.0)
    minus_dm = np.where((down > up) & (down > 0), down, 0.0)

    tr_smoothed = _wilder(true_range(h, low, c), period)
    plus_di = np.full_like(h, np.nan, dtype=float)
    minus_di = np.full_like(h, np.nan, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        plus_di = np.where(tr_smoothed != 0, 100.0 * _wilder(plus_dm, period) / tr_smoothed, np.nan)
        minus_di = np.where(tr_smoothed != 0, 100.0 * _wilder(minus_dm, period) / tr_smoothed, np.nan)

    denom = plus_di + minus_di
    dx = np.where(denom != 0, 100.0 * np.abs(plus_di - minus_di) / denom, np.nan)
    return _wilder(dx, period), plus_di, minus_di
