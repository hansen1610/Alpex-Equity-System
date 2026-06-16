"""FeatureSnapshot data access."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.feature_snapshot import FeatureSnapshot


async def upsert_snapshot(session: AsyncSession, rows: list[dict]) -> int:
    if not rows:
        return 0
    stmt = pg_insert(FeatureSnapshot).values(rows)
    # No natural unique constraint beyond PK(id,ts); dedupe upstream by instrument_id+ts via query.
    set_ = {
        "close": pg_insert(FeatureSnapshot).excluded.close,
        "features": pg_insert(FeatureSnapshot).excluded.features,
        "data_tier": pg_insert(FeatureSnapshot).excluded.data_tier,
    }
    stmt = stmt.on_conflict_do_update(index_elements=["instrument_id", "ts"], set_=set_)
    await session.execute(stmt)
    return len(rows)


async def get_latest(session: AsyncSession, instrument_id: int) -> FeatureSnapshot | None:
    stmt = (
        select(FeatureSnapshot)
        .where(FeatureSnapshot.instrument_id == instrument_id)
        .order_by(FeatureSnapshot.ts.desc())
        .limit(1)
    )
    return await session.scalar(stmt)
