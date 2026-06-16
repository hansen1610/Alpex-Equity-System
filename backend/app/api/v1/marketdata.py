"""Market-data endpoints (PRD §6, Phase 1 deliverable)."""

from __future__ import annotations

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_provider_dep, get_session
from app.core.logging import get_logger
from app.db.repositories import instrument_repo, ohlcv_repo
from app.providers.base import MarketDataProvider
from app.schemas.marketdata import (
    DataTier,
    InstrumentRef,
    Interval,
    OHLCVBar,
    Quote,
    Universe,
)

router = APIRouter(prefix="/marketdata", tags=["marketdata"])
_log = get_logger(__name__)


def _row_to_bar(row) -> OHLCVBar:
    return OHLCVBar(
        ts=row.ts,
        symbol="",  # filled by caller
        open=Decimal(row.open),
        high=Decimal(row.high),
        low=Decimal(row.low),
        close=Decimal(row.close),
        volume=int(row.volume),
        value=Decimal(row.value) if row.value is not None else None,
        granularity=Interval(row.granularity),
        source=row.source,
        data_tier=DataTier(row.data_tier),
    )


@router.get("/universe", response_model=list[InstrumentRef])
async def get_universe(
    index: Universe = Query(Universe.LQ45),
    session: AsyncSession = Depends(get_session),
) -> list[InstrumentRef]:
    instruments = await instrument_repo.list_universe(session, index.value)
    return [InstrumentRef(symbol=i.symbol, name=i.name, sector=i.sector) for i in instruments]


@router.get("/{symbol}/history", response_model=list[OHLCVBar])
async def get_history(
    symbol: str,
    interval: Interval = Query(Interval.D1),
    period: str | None = Query(None, description="e.g. '1mo', '1y'"),
    session: AsyncSession = Depends(get_session),
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> list[OHLCVBar]:
    # DB-first; backfill from the provider when empty.
    instrument = await instrument_repo.get_or_create_instrument(session, symbol)
    rows = await ohlcv_repo.get_history(
        session, instrument.id, granularity=interval.value, limit=5000
    )
    if not rows:
        res = await provider.get_history(symbol, interval=interval, period=period)
        if not res.ok:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={"status": res.status.value, "reason": res.reason},
            )
        bars = res.data
        await ohlcv_repo.upsert_bars(
            session,
            [
                {
                    "instrument_id": instrument.id,
                    "ts": b.ts,
                    "granularity": b.granularity.value,
                    "open": b.open,
                    "high": b.high,
                    "low": b.low,
                    "close": b.close,
                    "volume": b.volume,
                    "value": b.value,
                    "source": b.source,
                    "data_tier": b.data_tier.value,
                }
                for b in bars
            ],
        )
        await session.commit()
        return bars

    return [_bar_from_row(row, symbol) for row in rows]


def _bar_from_row(row, symbol: str) -> OHLCVBar:
    bar = _row_to_bar(row)
    # OHLCVBar is frozen; rebuild with symbol set.
    return bar.model_copy(update={"symbol": symbol})


@router.get("/{symbol}/quote", response_model=Quote)
async def get_quote(
    symbol: str,
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> Quote:
    res = await provider.get_quote(symbol)
    if not res.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": res.status.value, "reason": res.reason},
        )
    return res.data
