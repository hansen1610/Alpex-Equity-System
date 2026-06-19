"""Fibonacci endpoint (PRD §12A). Runs the setup analysis for a symbol."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import get_provider_dep
from app.engines.features.service import FeatureEngine
from app.engines.fibonacci.service import FibonacciEngine
from app.providers.base import MarketDataProvider
from app.schemas.fibonacci import FibSetup
from app.schemas.marketdata import Interval
from app.workers.context import build_validation_context

router = APIRouter(prefix="/fibonacci", tags=["fibonacci"])


@router.get("/{symbol}", response_model=FibSetup)
async def fib_setup(
    symbol: str,
    period: str = Query("1y"),
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> FibSetup:
    """Detect the Fibonacci retracement/extension setup + confidence score for a symbol."""
    bars = await provider.get_history(symbol, interval=Interval.D1, period=period)
    if not bars.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": bars.status.value, "reason": bars.reason},
        )
    fv = await FeatureEngine().compute(bars.data)
    ctx = await build_validation_context(symbol, bars.data)
    out = await FibonacciEngine().analyze(
        bars.data,
        adx=fv.data.adx if fv.ok else None,
        ema_stack_bullish=(
            fv.ok and fv.data.ema20 is not None and fv.data.ema50 is not None and fv.data.ema200 is not None
            and fv.data.ema20 > fv.data.ema50 > fv.data.ema200
        ),
        market_structure=fv.data.market_structure if fv.ok else None,
        breadth_positive=ctx.breadth_positive,
        sector_leading=ctx.sector_leading,
    )
    if not out.ok:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={"status": out.status.value, "reason": out.reason},
        )
    return out.data
