"""OHLCV data access — bulk upsert + history retrieval (TimescaleDB hypertable)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.ohlcv import OHLCV


async def upsert_bars(session: AsyncSession, rows: list[dict]) -> int:
    """Bulk upsert OHLCV rows keyed on (instrument_id, granularity, ts).

    Returns the number of rows processed.
    """
    if not rows:
        return 0
    stmt = (
        pg_insert(OHLCV)
        .values(rows)
        .on_conflict_do_update(
            constraint="uq_ohlcv_inst_gran_ts",
            set_={
                "open": pg_insert(OHLCV).excluded.open,
                "high": pg_insert(OHLCV).excluded.high,
                "low": pg_insert(OHLCV).excluded.low,
                "close": pg_insert(OHLCV).excluded.close,
                "volume": pg_insert(OHLCV).excluded.volume,
                "value": pg_insert(OHLCV).excluded.value,
                "source": pg_insert(OHLCV).excluded.source,
                "data_tier": pg_insert(OHLCV).excluded.data_tier,
            },
        )
    )
    await session.execute(stmt)
    return len(rows)


async def get_history(
    session: AsyncSession,
    instrument_id: int,
    *,
    granularity: str = "1d",
    start: datetime | None = None,
    end: datetime | None = None,
    limit: int | None = None,
) -> list[OHLCV]:
    stmt = (
        select(OHLCV)
        .where(
            OHLCV.instrument_id == instrument_id,
            OHLCV.granularity == granularity,
        )
        .order_by(OHLCV.ts.asc())
    )
    if start is not None:
        stmt = stmt.where(OHLCV.ts >= start)
    if end is not None:
        stmt = stmt.where(OHLCV.ts <= end)
    if limit is not None:
        stmt = stmt.limit(limit)
    result = await session.execute(stmt)
    return list(result.scalars().all())


async def count_bars(session: AsyncSession, instrument_id: int | None = None) -> int:
    from sqlalchemy import func

    stmt = select(func.count()).select_from(OHLCV)
    if instrument_id is not None:
        stmt = stmt.where(OHLCV.instrument_id == instrument_id)
    result = await session.execute(stmt)
    return int(result.scalar_one())
