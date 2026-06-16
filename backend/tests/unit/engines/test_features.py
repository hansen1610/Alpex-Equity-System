"""Unit tests for pure indicator functions (EMA, SMA, RSI)."""

from __future__ import annotations

import math

import numpy as np

from app.engines.features.indicators import ema, rsi, sma


def test_sma_basic():
    out = sma([1.0, 2.0, 3.0, 4.0], 2)
    assert math.isnan(out[0])
    assert out[1] == 1.5
    assert out[3] == 3.5


def test_ema_strictly_increases_for_rising_series():
    out = ema([1.0, 2.0, 3.0, 4.0, 5.0], 3)
    assert out[0] == 1.0
    assert all(out[i] < out[i + 1] for i in range(len(out) - 1))


def test_rsi_near_100_for_pure_uptrend():
    closes = [float(x) for x in range(1, 40)]
    out = rsi(closes, 14)
    assert math.isnan(out[0])
    assert out[-1] > 95.0  # all gains, zero losses → RSI → 100


def test_rsi_near_0_for_pure_downtrend():
    closes = [float(x) for x in range(40, 1, -1)]
    out = rsi(closes, 14)
    assert out[-1] < 5.0


def test_returns_are_numpy_arrays():
    assert isinstance(ema([1.0, 2.0, 3.0], 2), np.ndarray)
    assert isinstance(rsi([1.0, 2.0, 3.0, 4.0, 5.0] * 4, 14), np.ndarray)
