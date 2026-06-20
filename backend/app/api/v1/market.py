"""Market intelligence endpoint (PRD §9)."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.engines.market_intelligence.service import MarketIntelligenceEngine

router = APIRouter(prefix="/market", tags=["market"])


@router.get("")
async def market_assessment() -> dict:
    out = await MarketIntelligenceEngine().assess()
    if not out.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": out.status.value, "reason": out.reason},
        )
    return out.data
