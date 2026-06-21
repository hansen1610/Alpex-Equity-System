"""API v1 router composition."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import (
    decision,
    evaluation,
    execute,
    features,
    fibonacci,
    market,
    marketdata,
    portfolio,
    prediction,
    rankings,
    sentiment,
    settings,
    system,
    trades,
)

api_router = APIRouter()
api_router.include_router(system.router)
api_router.include_router(marketdata.router)
api_router.include_router(features.router)
api_router.include_router(rankings.router)
api_router.include_router(evaluation.router)
api_router.include_router(prediction.router)
api_router.include_router(decision.router)
api_router.include_router(portfolio.router)
api_router.include_router(trades.router)
api_router.include_router(execute.router)
api_router.include_router(fibonacci.router)
api_router.include_router(market.router)
api_router.include_router(sentiment.router)
api_router.include_router(settings.router)
