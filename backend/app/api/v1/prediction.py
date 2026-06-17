"""Prediction endpoints (PRD §13). Train the ensemble and run inference."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_provider_dep, get_session
from app.core.logging import get_logger
from app.db.repositories import instrument_repo
from app.engines.features.service import FeatureEngine
from app.engines.prediction.service import PredictionEngine
from app.providers.base import MarketDataProvider
from app.schemas.marketdata import Interval, Universe
from app.schemas.prediction import Prediction, TrainingReport

router = APIRouter(prefix="/predict", tags=["prediction"])
_log = get_logger(__name__)


def _fail(result) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail={"status": result.status.value, "reason": result.reason},
    )


@router.post("/train", response_model=TrainingReport)
async def train(
    index: Universe = Query(Universe.LQ45),
    limit: int = Query(10, ge=3, le=45),
    period: str = Query("2y"),
    session: AsyncSession = Depends(get_session),
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> TrainingReport:
    """Train XGB/LGBM/RF on `limit` universe symbols. Slow (network-bound)."""
    instruments = (await instrument_repo.list_universe(session, index.value))[:limit]
    symbols_bars: dict[str, list] = {}
    for inst in instruments:
        res = await provider.get_history(inst.symbol, interval=Interval.D1, period=period)
        if res.ok and len(res.data) >= 250:
            symbols_bars[inst.symbol] = res.data
    out = await PredictionEngine().train(symbols_bars)
    if not out.ok:
        raise _fail(out)
    return out.data


@router.get("/{symbol}", response_model=list[Prediction])
async def predict(
    symbol: str,
    period: str = Query("1y"),
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> list[Prediction]:
    """Run all trained models for a symbol. Requires a trained ensemble."""
    bars = await provider.get_history(symbol, interval=Interval.D1, period=period)
    if not bars.ok:
        raise _fail(bars)
    fv = await FeatureEngine().compute(bars.data)
    if not fv.ok:
        raise _fail(fv)
    out = await PredictionEngine().predict(fv.data)
    if not out.ok:
        raise _fail(out)
    return out.data
