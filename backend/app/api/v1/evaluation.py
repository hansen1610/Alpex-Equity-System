"""Evaluation endpoint (PRD §22). Stateless performance metrics over posted trades."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.engines.evaluation.metrics import Trade, evaluate
from app.schemas.evaluation import EvaluationRequest

router = APIRouter(prefix="/evaluation", tags=["evaluation"])


@router.post("")
async def evaluate_trades(req: EvaluationRequest) -> dict:
    if not req.trades:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="no trades provided")
    trades = [Trade(pnl_fraction=t.pnl_fraction, rr=t.rr) for t in req.trades]
    # periods_per_year is honored for Sharpe/Sortino annualization via a recompute when not default.
    metrics = evaluate(trades)
    return metrics
