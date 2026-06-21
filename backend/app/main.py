"""FastAPI application factory + lifespan (PRD §24)."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import api_router
from app.core.config import get_settings
from app.core.db import dispose_engine
from app.core.logging import configure_logging, get_logger
from app.workers.scheduler import start_scheduler, stop_scheduler

_log = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    s = get_settings()
    _log.info("app.startup", env=s.app_env, mode=s.trading_mode, provider=s.data_provider)

    # The ingest scheduler polls the whole universe every minute — in dev that
    # saturates the (rate-limited) yfinance provider and makes the API sluggish.
    # Default OFF; enable explicitly with SCHEDULER_ENABLED=true when wanted.
    if s.scheduler_enabled and not s.is_live:
        try:
            await start_scheduler()
        except Exception as exc:
            _log.warning("app.scheduler_disabled", error=str(exc))

    # Load runtime-customizable setting overrides from the DB into memory.
    try:
        from app.core.db import get_session_factory
        from app.core.runtime_settings import load_overrides_from_db

        factory = get_session_factory()
        async with factory() as session:
            await load_overrides_from_db(session)
        _log.info("app.overrides_loaded")
    except Exception as exc:
        _log.warning("app.overrides_load_failed", error=str(exc))

    yield

    await stop_scheduler()
    await dispose_engine()
    _log.info("app.shutdown")


def create_app() -> FastAPI:
    s = get_settings()
    app = FastAPI(
        title="Alpex Equity System",
        description="Indonesian (IDX/BEI) AI equity trading platform — API.",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if s.is_dev else [],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")
    return app


# Uvicorn entrypoint: `uvicorn app.main:app`
app = create_app()


def run() -> None:
    """Console-script entrypoint (`alpex`)."""
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=get_settings().is_dev)
