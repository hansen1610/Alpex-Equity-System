"""Unit tests for the ranking engine (PRD §12)."""

from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal

from app.engines.ranking.service import RankingEngine
from app.schemas.features import FeatureVector


def _fv(symbol: str, *, bull: bool = True, rsi: float = 60, adx: float = 25, macd_hist: float = 1.0, close: float = 100, ema200: float = 95) -> FeatureVector:
    ema20, ema50 = (110.0, 105.0) if bull else (90.0, 95.0)
    return FeatureVector(
        symbol=symbol, as_of=datetime.now(UTC), close=Decimal(str(close)),
        ema20=ema20, ema50=ema50, ema200=ema200, rsi=rsi, macd=None, macd_signal=None,
        macd_hist=macd_hist, vwap=None, atr=2.0, adx=adx, plus_di=None, minus_di=None,
        trend_strength=adx, support=None, resistance=None, market_structure="HH_HL",
        bullish=bull, bearish=not bull, data_tier=3,
    )


async def test_rank_orders_by_score_desc():
    fvs = [
        _fv("BEAR", bull=False, rsi=35, adx=15, macd_hist=-1.0, ema200=110, close=90),
        _fv("BULL", bull=True, rsi=65, adx=30, macd_hist=1.0, ema200=95, close=110),
    ]
    res = await RankingEngine().rank(fvs)
    assert res.ok
    assert res.data[0].symbol == "BULL"
    assert res.data[0].rank == 1
    assert res.data[0].score > res.data[1].score


async def test_scores_in_0_100_and_top_n():
    fvs = [_fv(f"S{i}", bull=(i % 2 == 0), rsi=40 + i, adx=10 + i) for i in range(25)]
    res = await RankingEngine().rank(fvs)
    assert res.ok
    assert len(res.data) == 20  # TOP_N
    assert all(0 <= r.score <= 100 for r in res.data)
    assert [r.rank for r in res.data] == list(range(1, 21))


async def test_empty_returns_insufficient():
    res = await RankingEngine().rank([])
    assert not res.ok
    assert res.status.value == "INSUFFICIENT_DATA"
