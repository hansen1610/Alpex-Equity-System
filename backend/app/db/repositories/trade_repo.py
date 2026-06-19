"""Trade log data access (PRD §18/§20)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.trade import Trade


async def insert_trade(session: AsyncSession, row: dict) -> Trade:
    trade = Trade(**row)
    session.add(trade)
    await session.flush()
    return trade


async def recent_trades(session: AsyncSession, limit: int = 50) -> list[Trade]:
    result = await session.execute(select(Trade).order_by(Trade.ts.desc()).limit(limit))
    return list(result.scalars().all())
