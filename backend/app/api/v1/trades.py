"""Trades endpoint (PRD §18/§20). Recent execution log."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.db.repositories import trade_repo

router = APIRouter(prefix="/trades", tags=["trades"])


@router.get("")
async def get_trades(
    limit: int = Query(50, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
) -> list[dict]:
    rows = await trade_repo.recent_trades(session, limit)
    return [
        {
            "ts": t.ts.isoformat(),
            "symbol": t.symbol,
            "side": t.side,
            "qty": float(t.qty),
            "price": float(t.price),
            "notional": float(t.notional),
            "realized_pnl": float(t.realized_pnl),
            "reason": t.reason,
            "source": t.source,
        }
        for t in rows
    ]
