"""System endpoints: health, readiness, version, engine manifest."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core import redis as redis_client
from app.engines.registry import engine_names, get_engine

router = APIRouter(tags=["system"])

_VERSION = "0.1.0"


@router.get("/health")
async def health() -> dict:
    return {"status": "ok", "version": _VERSION}


@router.get("/health/ready")
async def ready(session: AsyncSession = Depends(get_session)) -> dict:
    checks: dict[str, str] = {}
    # DB
    try:
        await session.execute(text("SELECT 1"))
        checks["db"] = "ok"
    except Exception as exc:
        checks["db"] = f"error: {exc}"
    # Redis (optional — degraded, not fatal)
    r = await redis_client.get_redis()
    checks["redis"] = "ok" if r is not None else "unavailable"
    ready = checks.get("db") == "ok"
    return {"ready": ready, "checks": checks}


@router.get("/version")
async def version() -> dict:
    return {"version": _VERSION}


@router.get("/engines")
async def engines() -> dict:
    """Report each engine's healthcheck status (shows stub vs implemented)."""
    out: dict[str, dict] = {}
    for name in engine_names():
        try:
            eng = get_engine(name)
            h = await eng.healthcheck()
            out[name] = {"status": h.status, "detail": h.detail}
        except Exception as exc:
            out[name] = {"status": "error", "detail": str(exc)}
    return {"engines": out}
