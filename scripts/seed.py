"""Seed the IDX universe into the database.

Run from repo root (Git Bash):  py -3.12 scripts/seed.py
Requires the Docker stack to be up and migrations applied.
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

# Make `app` importable (backend/ on sys.path).
BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))

from app.core.db import dispose_engine, get_session_factory  # noqa: E402
from app.core.logging import configure_logging, get_logger  # noqa: E402
from app.db.seed import load_seed  # noqa: E402


async def main() -> None:
    configure_logging()
    log = get_logger("seed")
    factory = get_session_factory()
    async with factory() as session:
        counts = await load_seed(session)
    await dispose_engine()
    log.info("seed.done", counts=counts)
    print("Seed complete:", counts)


if __name__ == "__main__":
    asyncio.run(main())
