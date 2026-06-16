"""Market-data DTOs and enums (Pydantic v2).

These are the *contracts* between providers, engines, and the API. Engines depend
on these, never on concrete provider classes.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Universe(str, Enum):
    """IDX index universes (PRD §4)."""

    LQ45 = "LQ45"
    IDX80 = "IDX80"
    KOMPAS100 = "KOMPAS100"
    TOP200 = "TOP200"


class Interval(str, Enum):
    """Supported bar granularities."""

    M1 = "1m"
    M5 = "5m"
    M15 = "15m"
    H1 = "1h"
    D1 = "1d"


class DataTier(int, Enum):
    """PRD §6 data governance tier (lower is more authoritative)."""

    TIER1_OFFICIAL = 1  # BEI / emiten filings
    TIER2_MARKET = 2  # Yahoo / Google / broker feed
    TIER3_RESEARCH = 3  # Kaggle / research / yfinance backfill
    TIER4_INTEL = 4  # TradingView / Stockbit / news


class Exchange(str, Enum):
    IDX = "IDX"


class OHLCVBar(BaseModel):
    """A single open/high/low/close/volume bar. Decimal-backed (no float money)."""

    model_config = ConfigDict(frozen=True)

    ts: datetime
    symbol: str
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: int
    value: Decimal | None = None
    granularity: Interval = Interval.D1
    source: str = "unknown"
    data_tier: DataTier = DataTier.TIER3_RESEARCH


class Quote(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    price: Decimal
    ts: datetime
    day_open: Decimal | None = None
    day_high: Decimal | None = None
    day_low: Decimal | None = None
    prev_close: Decimal | None = None
    volume: int | None = None
    source: str = "unknown"
    data_tier: DataTier = DataTier.TIER3_RESEARCH


class InstrumentMeta(BaseModel):
    model_config = ConfigDict(frozen=True)

    symbol: str
    name: str | None = None
    exchange: Exchange = Exchange.IDX
    sector: str | None = None
    listing_tier: str | None = None
    currency: str = "IDR"


class InstrumentRef(BaseModel):
    """Lightweight instrument reference used in universe listings."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    name: str | None = None
    sector: str | None = None


class HistoryRequest(BaseModel):
    symbol: str
    interval: Interval = Interval.D1
    period: str | None = Field(None, description="yfinance-style period e.g. '1mo', '1y'")
    start: datetime | None = None
    end: datetime | None = None
