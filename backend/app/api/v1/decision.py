"""Decision endpoint (PRD §13-§15). Runs the full Phase 3 pipeline for a symbol."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.decision import DecisionBundle
from app.workers.decision_pipeline import run_decision

router = APIRouter(prefix="/decision", tags=["decision"])


@router.get("/{symbol}", response_model=DecisionBundle)
async def decide(symbol: str, period: str = Query("1y")) -> DecisionBundle:
    """features -> predict -> consensus -> risk -> decision (persisting signals)."""
    out = await run_decision(symbol, period=period)
    if not out.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": out.status.value, "reason": out.reason},
        )
    return out.data
