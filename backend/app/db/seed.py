"""Seed the instrument universe from ``data/seed/*.csv`` (PRD §4).

NOTE: the CSVs are STARTER reference data. Before any production/paper use, refresh
them against the official IDX constituent lists (PRD data-integrity principle —
applies to market data; reference lists are human-curated and must be current).
"""

from __future__ import annotations

import csv
from datetime import date
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.db.repositories import instrument_repo

_log = get_logger(__name__)

# index_name -> filename. Files live under <repo_root>/data/seed/.
INDEX_FILES: dict[str, str] = {
    "LQ45": "LQ45.csv",
    "IDX80": "IDX80.csv",
    "KOMPAS100": "Kompas100.csv",
}

DEFAULT_SEED_DIR = Path(__file__).resolve().parents[3] / "data" / "seed"


async def load_seed(
    session: AsyncSession,
    seed_dir: Path | None = None,
    as_of: date | None = None,
) -> dict[str, int]:
    """Idempotently load all index universes. Returns {index_name: member_count}."""
    seed_dir = seed_dir or DEFAULT_SEED_DIR
    as_of = as_of or date.today()
    counts: dict[str, int] = {}

    for index_name, fname in INDEX_FILES.items():
        path = seed_dir / fname
        if not path.exists():
            _log.warning("seed.missing_file", path=str(path))
            continue
        instrument_ids: list[int] = []
        with path.open(newline="", encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                symbol = (row.get("symbol") or "").strip().upper()
                if not symbol:
                    continue
                inst = await instrument_repo.get_or_create_instrument(
                    session,
                    symbol,
                    name=(row.get("name") or "").strip() or None,
                    sector=(row.get("sector") or "").strip() or None,
                    exchange="IDX",
                )
                instrument_ids.append(inst.id)
        await instrument_repo.upsert_memberships(session, index_name, instrument_ids, as_of)
        counts[index_name] = len(instrument_ids)
        _log.info("seed.loaded", index=index_name, members=len(instrument_ids))

    await session.commit()
    return counts
