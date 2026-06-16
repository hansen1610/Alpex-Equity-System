"""Technical indicator functions (PRD §11).

Pure functions over numpy arrays — trivially testable and reusable by the ranking,
fibonacci, and prediction engines. Implemented: ema/sma, rsi, macd, atr/true_range,
adx (+DI/-DI), vwap, support_resistance, market_structure.
"""

from __future__ import annotations

from app.engines.features.indicators.adx import adx
from app.engines.features.indicators.atr import atr, true_range
from app.engines.features.indicators.ema import ema, sma
from app.engines.features.indicators.macd import macd
from app.engines.features.indicators.rsi import rsi
from app.engines.features.indicators.sr import support_resistance
from app.engines.features.indicators.structure import market_structure
from app.engines.features.indicators.vwap import vwap

__all__ = [
    "adx",
    "atr",
    "ema",
    "macd",
    "market_structure",
    "rsi",
    "sma",
    "support_resistance",
    "true_range",
    "vwap",
]
