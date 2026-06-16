"""APScheduler wiring — runs the ingest loop on a fixed interval (PRD §10: every 1 min)."""

from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.core.config import get_settings
from app.core.logging import get_logger
from app.providers.registry import get_provider
from app.workers.ingest_loop import run_ingest_cycle

_log = get_logger(__name__)

_scheduler: AsyncIOScheduler | None = None


def get_scheduler() -> AsyncIOScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone="UTC")
    return _scheduler


async def start_scheduler() -> None:
    s = get_settings()
    sched = get_scheduler()
    if sched.running:
        return

    sched.add_job(
        _ingest_tick,
        trigger="interval",
        seconds=s.scanner_interval_seconds,
        id="ingest_loop",
        replace_existing=True,
        max_instances=1,
    )
    sched.start()
    _log.info("scheduler.started", interval_s=s.scanner_interval_seconds)


async def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None and _scheduler.running:
        _scheduler.shutdown(wait=False)
    _scheduler = None


async def _ingest_tick() -> None:
    try:
        await run_ingest_cycle(get_provider())
    except Exception as exc:
        _log.error("scheduler.ingest_error", error=str(exc))
