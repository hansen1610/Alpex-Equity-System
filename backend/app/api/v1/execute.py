"""Execution endpoint (PRD §19). Decision -> size -> paper BUY when TRADE."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, status

from app.workers.execution_pipeline import run_execution

router = APIRouter(prefix="/execute", tags=["execution"])


@router.post("/{symbol}")
async def execute(symbol: str, period: str = Query("1y")) -> dict:
    out = await run_execution(symbol, period=period)
    if not out.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": out.status.value, "reason": out.reason},
        )
    return out.data
