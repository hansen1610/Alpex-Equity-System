"""Ingest loop — polls the provider for the seeded universe and publishes updates.

Source of truth is the DB (``ohlcv``). A stalled provider degrades gracefully:
each symbol is fetched independently and a failure becomes a ``WAIT`` Result that
is logged but never crashes the loop.
"""

from __future__ import annotations

from app.core import redis as redis_client
from app.core.db import get_session_factory
from app.core.logging import get_logger
from app.db.repositories import instrument_repo
from app.providers.base import MarketDataProvider
from app.schemas.marketdata import Universe

_log = get_logger(__name__)

SCAN_INDICES = (Universe.LQ45, Universe.IDX80, Universe.KOMPAS100)


async def run_ingest_cycle(provider: MarketDataProvider) -> dict:
    """Fetch a quote for every seeded constituent and fan-out via Redis pub/sub."""
    factory = get_session_factory()
    published = 0
    symbols_seen = 0

    async with factory() as session:
        for index in SCAN_INDICES:
            instruments = await instrument_repo.list_universe(session, index.value)
            for inst in instruments:
                symbols_seen += 1
                res = await provider.get_quote(inst.symbol)
                if not res.ok:
                    _log.info("ingest.skip", symbol=inst.symbol, status=res.status.value)
                    continue
                await redis_client.publish(
                    "alpex:scanner:update",
                    {
                        "symbol": inst.symbol,
                        "price": str(res.data.price),
                        "ts": res.data.ts.isoformat(),
                        "source": res.data.source,
                        "tier": res.data.data_tier.value,
                    },
                )
                published += 1
        await session.commit()

    _log.info("ingest.cycle_done", symbols=symbols_seen, published=published)
    return {"symbols": symbols_seen, "published": published}
