"""Shared pytest fixtures.

Unit tests (pure functions) need nothing. Integration/smoke tests require the
Docker stack (TimescaleDB + Redis) and applied Alembic migrations; they skip
gracefully with a helpful message when the DB is unreachable.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import pytest_asyncio

BACKEND = Path(__file__).resolve().parents[1]


def _db_reachable() -> bool:
    import asyncio

    async def _ping() -> bool:
        from sqlalchemy import text

        from app.core.db import dispose_engine, get_session_factory

        try:
            factory = get_session_factory()
            async with factory() as session:
                await session.execute(text("SELECT 1"))
            return True
        except Exception:
            return False
        finally:
            await dispose_engine()

    return asyncio.run(_ping())


def _apply_migrations() -> None:
    from alembic import command
    from alembic.config import Config

    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "alembic"))
    command.upgrade(cfg, "head")


@pytest.fixture(scope="session")
def db_ready():
    if not _db_reachable():
        pytest.skip("TimescaleDB unreachable — run `docker compose up -d` first", allow_module_level=False)
    _apply_migrations()
    yield True


@pytest_asyncio.fixture
async def db_session():
    from app.core.db import dispose_engine, get_session_factory

    factory = get_session_factory()
    async with factory() as session:
        yield session
    await dispose_engine()


@pytest_asyncio.fixture
async def seeded(db_session, db_ready):
    from app.db.seed import load_seed

    await load_seed(db_session)
    yield db_session


@pytest_asyncio.fixture
async def client():
    from httpx import ASGITransport, AsyncClient

    from app.core.db import dispose_engine
    from app.main import create_app

    app = create_app()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    # Dispose the global engine so it doesn't leak onto the next test's event loop
    # (asyncpg connections are bound to the loop they were created on).
    await dispose_engine()
