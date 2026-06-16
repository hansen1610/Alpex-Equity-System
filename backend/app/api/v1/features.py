"""Feature endpoints (PRD §11). Compute the indicator vector for a symbol on demand."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_provider_dep, get_session
from app.core.logging import get_logger
from app.db.repositories import feature_repo, instrument_repo
from app.engines.features.service import FeatureEngine
from app.providers.base import MarketDataProvider
from app.schemas.features import FeatureVector
from app.schemas.marketdata import Interval

router = APIRouter(prefix="/features", tags=["features"])
_log = get_logger(__name__)


@router.get("/{symbol}", response_model=FeatureVector)
async def get_features(
    symbol: str,
    interval: Interval = Query(Interval.D1),
    period: str = Query("1y"),
    persist: bool = Query(True),
    session: AsyncSession = Depends(get_session),
    provider: MarketDataProvider = Depends(get_provider_dep),
) -> FeatureVector:
    res = await provider.get_history(symbol, interval=interval, period=period)
    if not res.ok:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail={"status": res.status.value, "reason": res.reason})
    fv = await FeatureEngine().compute(res.data)
    if not fv.ok:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail={"status": fv.status.value, "reason": fv.reason})

    if persist:
        inst = await instrument_repo.get_or_create_instrument(session, symbol)
        await feature_repo.upsert_snapshot(
            session,
            [{
                "instrument_id": inst.id,
                "ts": fv.data.as_of,
                "close": fv.data.close,
                "features": fv.data.model_dump(mode="json"),
                "data_tier": fv.data.data_tier,
            }],
        )
        await session.commit()
    return fv.data
