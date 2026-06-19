"""Portfolio state data access (PRD §20). Single-row cash/capital tracker."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.portfolio_state import PortfolioState


async def get_or_init_state(session: AsyncSession, capital: Decimal) -> PortfolioState:
    """Return the single portfolio_state row, creating it (cash=capital) on first use."""
    state = await session.scalar(select(PortfolioState).where(PortfolioState.id == 1))
    if state is None:
        state = PortfolioState(id=1, capital=capital, cash=capital)
        session.add(state)
        await session.flush()
    return state


async def adjust_cash(session: AsyncSession, delta: Decimal, *, capital: Decimal) -> PortfolioState:
    state = await get_or_init_state(session, capital)
    state.cash = Decimal(state.cash) + delta
    return state
