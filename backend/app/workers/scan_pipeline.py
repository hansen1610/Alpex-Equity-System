"""Scan pipeline (PRD §10, §11, §12) — the Phase 2 orchestrator.

Lives in ``workers/`` because it sequences engines (features -> ranking), which
engines are not allowed to do directly (architecture rule). Fetches history per
universe symbol, computes features, ranks, and persists snapshots + rankings.
"""

from __future__ import annotations

from datetime import UTC, datetime

from app.core.db import get_session_factory
from app.core.logging import get_logger
from app.core.result import Result
from app.db.repositories import instrument_repo, ranking_repo
from app.engines.features.service import FeatureEngine
from app.engines.ranking.service import RankingEngine
from app.providers.registry import get_provider
from app.schemas.marketdata import Interval, Universe
from app.schemas.ranking import RankingRead

_log = get_logger(__name__)

MAX_SYMBOLS_PER_SCAN = 200


async def run_scan(
    index: Universe = Universe.LQ45,
    *,
    period: str = "1y",
    persist: bool = True,
    max_symbols: int | None = None,
) -> Result[list[RankingRead]]:
    provider = get_provider()
    feat = FeatureEngine()
    ranker = RankingEngine()
    cycle_ts = datetime.now(UTC)

    candidates = []
    sym_to_inst: dict[str, int] = {}

    factory = get_session_factory()
    async with factory() as session:
        instruments = (await instrument_repo.list_universe(session, index.value))[: MAX_SYMBOLS_PER_SCAN]
        if max_symbols is not None:
            instruments = instruments[:max_symbols]
        _log.info("scan.start", index=index.value, n=len(instruments))

        for inst in instruments:
            sym_to_inst[inst.symbol] = inst.id
            res = await provider.get_history(inst.symbol, interval=Interval.D1, period=period)
            if not res.ok:
                continue
            fv = await feat.compute(res.data)
            if fv.ok:
                candidates.append(fv.data)

        ranked = await ranker.rank(candidates)
        if not ranked.ok:
            return ranked

        if persist:
            rows = [
                {
                    "instrument_id": sym_to_inst[r.symbol],
                    "ts": cycle_ts,
                    "score": r.score,
                    "rank": r.rank,
                    "trend_direction": r.trend_direction,
                    "components": r.components,
                    "partial": r.partial,
                }
                for r in ranked.data
                if r.symbol in sym_to_inst
            ]
            await ranking_repo.upsert_rankings(session, rows)

        await session.commit()

    _log.info("scan.done", index=index.value, ranked=len(ranked.data), candidates=len(candidates))
    return ranked
