"""Build a ValidationContext (PRD §15) from bars + the latest ranking cycle.

Lives in ``workers/`` because it coordinates DB access across repos. Breadth =
advancers vs decliners in the latest scan; sector = whether the symbol's sector is
among the top-3 represented sectors. Both need a prior scan to exist (else None ->
``pending`` in the decision gate).
"""

from __future__ import annotations

from collections import Counter

from app.core.db import get_session_factory
from app.core.logging import get_logger
from app.db.repositories import instrument_repo, ranking_repo
from app.engines.decision.validators import ValidationContext
from app.schemas.marketdata import OHLCVBar

_log = get_logger(__name__)


async def build_validation_context(symbol: str, bars: list[OHLCVBar]) -> ValidationContext:
    breadth_positive: bool | None = None
    sector_leading: bool | None = None

    factory = get_session_factory()
    async with factory() as session:
        rows = await ranking_repo.latest_with_sector(session, 50)
        inst = await instrument_repo.get_instrument(session, symbol)
        await session.commit()

    if rows:
        bull = sum(1 for r, _sym, _sec in rows if r.trend_direction == "bullish")
        bear = sum(1 for r, _sym, _sec in rows if r.trend_direction == "bearish")
        breadth_positive = bull > bear
        sectors = [sec for _r, _sym, sec in rows if sec]
        if inst and inst.sector and sectors:
            top3 = {sec for sec, _count in Counter(sectors).most_common(3)}
            sector_leading = inst.sector in top3

    if breadth_positive is None or sector_leading is None:
        _log.info("validationctx.partial", symbol=symbol, breadth=breadth_positive, sector=sector_leading)

    return ValidationContext(
        bars=bars,
        breadth_positive=breadth_positive,
        sector_leading=sector_leading,
    )
