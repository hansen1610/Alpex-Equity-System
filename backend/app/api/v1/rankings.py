"""Ranking endpoints (PRD §12). Read latest cycle or trigger a fresh scan."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core.logging import get_logger
from app.db.repositories import ranking_repo
from app.schemas.marketdata import Universe
from app.schemas.ranking import RankingRead
from app.workers.scan_pipeline import run_scan

router = APIRouter(prefix="/rankings", tags=["rankings"])
_log = get_logger(__name__)


@router.get("", response_model=list[RankingRead])
async def get_rankings(
    limit: int = Query(20, ge=1, le=100),
    session: AsyncSession = Depends(get_session),
) -> list[RankingRead]:
    rows = await ranking_repo.latest_rankings(session, limit)
    return [
        RankingRead(
            symbol=symbol,
            as_of=row.ts,
            score=float(row.score),
            rank=int(row.rank),
            components=row.components,
            trend_direction=row.trend_direction,
            partial=bool(row.partial),
        )
        for row, symbol in rows
    ]


@router.post("/scan", response_model=list[RankingRead])
async def scan_rankings(
    index: Universe = Query(Universe.LQ45),
    period: str = Query("1y"),
) -> list[RankingRead]:
    """Run the scan pipeline (fetch -> features -> rank -> persist) and return rankings."""
    res = await run_scan(index=index, period=period, persist=True)
    if not res.ok:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail={"status": res.status.value, "reason": res.reason})
    _log.info("rankings.scan_done", index=index.value, n=len(res.data))
    return res.data
