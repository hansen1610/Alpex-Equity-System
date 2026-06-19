"""Portfolio endpoint (PRD §20)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.engines.portfolio.service import PortfolioEngine

router = APIRouter(prefix="/portfolio", tags=["portfolio"])


@router.get("")
async def get_portfolio() -> dict:
    out = await PortfolioEngine().snapshot()
    if not out.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": out.status.value, "reason": out.reason},
        )
    return out.data
