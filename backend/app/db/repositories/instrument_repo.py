"""Instrument + universe data access."""

from __future__ import annotations

from datetime import date

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.instrument import IndexMembership, Instrument


async def get_instrument(session: AsyncSession, symbol: str) -> Instrument | None:
    stmt = select(Instrument).where(Instrument.symbol == symbol)
    return await session.scalar(stmt)


async def get_or_create_instrument(
    session: AsyncSession, symbol: str, **fields: object
) -> Instrument:
    # exchange is NOT NULL with no server default; ensure a value so raw pg_insert
    # is valid and the ON CONFLICT set_ is never empty.
    fields = dict(fields)
    fields.setdefault("exchange", "IDX")
    stmt = (
        pg_insert(Instrument)
        .values(symbol=symbol, **fields)
        .on_conflict_do_update(index_elements=["symbol"], set_=fields)
        .returning(Instrument)
    )
    result = await session.execute(stmt)
    return result.scalar_one()


async def upsert_memberships(
    session: AsyncSession, index_name: str, instrument_ids: list[int], as_of: date
) -> int:
    if not instrument_ids:
        return 0
    rows = [
        {"instrument_id": iid, "index_name": index_name, "as_of": as_of}
        for iid in instrument_ids
    ]
    stmt = (
        pg_insert(IndexMembership)
        .values(rows)
        .on_conflict_do_nothing()
    )
    # No unique constraint yet on (instrument_id, index_name, as_of) — rely on idempotency via as_of runs.
    await session.execute(stmt)
    return len(rows)


async def list_universe(
    session: AsyncSession, index_name: str, as_of: date | None = None
) -> list[Instrument]:
    """Return the most recent known constituents of an index."""
    stmt = (
        select(Instrument)
        .join(IndexMembership, IndexMembership.instrument_id == Instrument.id)
        .where(IndexMembership.index_name == index_name)
        .order_by(Instrument.symbol)
    )
    if as_of is not None:
        stmt = stmt.where(IndexMembership.as_of <= as_of)
    result = await session.execute(stmt)
    return list(result.scalars().unique().all())
