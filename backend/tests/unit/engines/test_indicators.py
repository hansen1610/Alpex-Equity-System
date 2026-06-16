"""Unit tests for the Phase 2 indicators (macd, atr, adx, vwap, support_resistance, structure)."""

from __future__ import annotations

import math

import numpy as np

from app.engines.features import indicators as ind


def test_macd_positive_on_uptrend():
    closes = np.arange(1, 101, dtype=float)
    macd_line, _signal, hist = ind.macd(closes)
    assert macd_line[-1] > 0
    assert hist.shape == closes.shape


def test_atr_positive_and_finite():
    high = np.arange(2, 52, dtype=float)
    low = np.arange(0, 50, dtype=float)
    close = np.arange(1, 51, dtype=float)
    a = ind.atr(high, low, close, 14)
    assert not math.isnan(a[-1]) and a[-1] > 0


def test_adx_finite_on_trend():
    rng = np.random.default_rng(1)
    close = np.cumsum(rng.random(150) * 0.5) + 10
    high, low = close + 0.5, close - 0.5
    adx_v, plus_di, minus_di = ind.adx(high, low, close, 14)
    assert not math.isnan(adx_v[-1]) and adx_v[-1] >= 0
    assert plus_di[-1] >= 0 and minus_di[-1] >= 0


def test_vwap_within_range():
    high = np.full(20, 11.0)
    low = np.full(20, 9.0)
    close = np.full(20, 10.0)
    vol = np.ones(20)
    out = ind.vwap(high, low, close, vol)
    assert 9.0 <= out[-1] <= 11.0


def test_support_resistance_rolling():
    high = np.arange(1, 41, dtype=float)
    low = np.arange(0.5, 40.5, dtype=float)
    support, resistance = ind.support_resistance(high, low, 10)
    assert support[-1] == low[-10:].min()
    assert resistance[-1] == high[-10:].max()


def test_market_structure_classifies():
    high = np.arange(1, 61, dtype=float)
    low = np.arange(0.5, 60.5, dtype=float)
    st = ind.market_structure(high, low, order=3)
    assert st["structure"] in {"neutral", "HH_HL", "mixed", "LH_LL"}
    assert isinstance(st["last_swing_high"], float)
