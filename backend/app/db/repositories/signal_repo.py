"""Signal data access (PRD §13)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.signal import Signal


async def upsert_signals(session: AsyncSession, rows: list[dict]) -> int:
    if not rows:
        return 0
    stmt = pg_insert(Signal).values(rows).on_conflict_do_update(
        constraint="uq_signal_inst_ts_model",
        set_={
            "direction": pg_insert(Signal).excluded.direction,
            "confidence": pg_insert(Signal).excluded.confidence,
            "expected_return": pg_insert(Signal).excluded.expected_return,
            "expected_risk": pg_insert(Signal).excluded.expected_risk,
        },
    )
    await session.execute(stmt)
    return len(rows)


async def latest_signals(session: AsyncSession, instrument_id: int) -> list[Signal]:
    latest_ts = await session.scalar(
        select(Signal.ts).where(Signal.instrument_id == instrument_id).order_by(Signal.ts.desc()).limit(1)
    )
    if latest_ts is None:
        return []
    stmt = select(Signal).where(Signal.instrument_id == instrument_id, Signal.ts == latest_ts)
    result = await session.execute(stmt)
    return list(result.scalars().all())
