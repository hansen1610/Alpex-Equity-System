"""Unit tests for FeatureEngine.compute over synthetic bars (no network/DB)."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from decimal import Decimal

from app.engines.features.service import MIN_BARS, FeatureEngine
from app.schemas.marketdata import DataTier, Interval, OHLCVBar


def _bars(n: int, start: float = 100.0) -> list[OHLCVBar]:
    base = datetime(2025, 1, 1, tzinfo=UTC)
    return [
        OHLCVBar(
            ts=base + timedelta(days=i),
            symbol="TEST",
            open=Decimal(start + i),
            high=Decimal(start + i + 1),
            low=Decimal(start + i - 0.5),
            close=Decimal(start + i),
            volume=1000 + i,
            granularity=Interval.D1,
            source="synth",
            data_tier=DataTier.TIER3_RESEARCH,
        )
        for i in range(n)
    ]


async def test_compute_insufficient_bars():
    res = await FeatureEngine().compute(_bars(30))
    assert not res.ok
    assert res.status.value == "INSUFFICIENT_DATA"


async def test_compute_full_vector():
    res = await FeatureEngine().compute(_bars(MIN_BARS + 150))
    assert res.ok
    fv = res.data
    assert fv.symbol == "TEST"
    assert fv.rsi is not None and 0 <= fv.rsi <= 100
    assert fv.adx is not None  # warmed up with >200 bars
    assert fv.ema200 is not None
