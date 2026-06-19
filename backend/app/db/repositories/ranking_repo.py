"""Ranking data access."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.ranking import Ranking


async def upsert_rankings(session: AsyncSession, rows: list[dict]) -> int:
    if not rows:
        return 0
    stmt = pg_insert(Ranking).values(rows).on_conflict_do_update(
        index_elements=["instrument_id", "ts"],
        set_={
            "score": pg_insert(Ranking).excluded.score,
            "rank": pg_insert(Ranking).excluded.rank,
            "components": pg_insert(Ranking).excluded.components,
            "partial": pg_insert(Ranking).excluded.partial,
        },
    )
    await session.execute(stmt)
    return len(rows)


async def latest_rankings(session: AsyncSession, limit: int = 20) -> list[tuple[Ranking, str]]:
    """Most recent ranking cycle, top `limit` by rank. Returns (ranking, symbol)."""
    latest_ts = await session.scalar(
        select(Ranking.ts).order_by(Ranking.ts.desc()).limit(1)
    )
    if latest_ts is None:
        return []
    from app.db.models.instrument import Instrument

    stmt = (
        select(Ranking, Instrument.symbol)
        .join(Instrument, Instrument.id == Ranking.instrument_id)
        .where(Ranking.ts == latest_ts)
        .order_by(Ranking.rank.asc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return [(row[0], row[1]) for row in result.all()]


async def latest_cycle_ts(session: AsyncSession) -> datetime | None:
    return await session.scalar(select(Ranking.ts).order_by(Ranking.ts.desc()).limit(1))


async def latest_with_sector(
    session: AsyncSession, limit: int = 50
) -> list[tuple[Ranking, str, str | None]]:
    """Latest ranking cycle joined to instrument sector: (ranking, symbol, sector)."""
    from app.db.models.instrument import Instrument

    latest_ts = await session.scalar(select(Ranking.ts).order_by(Ranking.ts.desc()).limit(1))
    if latest_ts is None:
        return []
    stmt = (
        select(Ranking, Instrument.symbol, Instrument.sector)
        .join(Instrument, Instrument.id == Ranking.instrument_id)
        .where(Ranking.ts == latest_ts)
        .order_by(Ranking.rank.asc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return [(row[0], row[1], row[2]) for row in result.all()]
