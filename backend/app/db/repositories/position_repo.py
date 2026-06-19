"""Position data access (PRD §20)."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.position import Position


async def get_position(session: AsyncSession, instrument_id: int) -> Position | None:
    return await session.scalar(select(Position).where(Position.instrument_id == instrument_id))


async def list_open_positions(session: AsyncSession) -> list[Position]:
    result = await session.execute(select(Position).order_by(Position.opened_at.desc()))
    return list(result.scalars().all())


async def apply_buy(
    session: AsyncSession, instrument_id: int, symbol: str, qty: Decimal, price: Decimal
) -> Position:
    """Increase a long position (quantity-weighted average price)."""
    pos = await get_position(session, instrument_id)
    if pos is None:
        pos = Position(instrument_id=instrument_id, symbol=symbol, side="LONG", qty=qty, avg_price=price)
        session.add(pos)
        return pos
    new_qty = Decimal(pos.qty) + qty
    new_avg = (Decimal(pos.qty) * Decimal(pos.avg_price) + qty * price) / new_qty
    pos.qty = new_qty
    pos.avg_price = new_avg
    return pos


async def apply_sell(
    session: AsyncSession, instrument_id: int, qty: Decimal, price: Decimal
) -> tuple[Decimal, Decimal]:
    """Reduce a long position. Returns (realized_pnl, remaining_qty). Closes when empty."""
    pos = await get_position(session, instrument_id)
    if pos is None or Decimal(pos.qty) <= 0:
        return Decimal("0"), Decimal("0")
    sell_qty = min(qty, Decimal(pos.qty))
    realized = (price - Decimal(pos.avg_price)) * sell_qty
    remaining = Decimal(pos.qty) - sell_qty
    if remaining <= 0:
        await session.delete(pos)
    else:
        pos.qty = remaining
    return realized, remaining
