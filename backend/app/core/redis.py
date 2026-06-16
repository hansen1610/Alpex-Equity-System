"""Async Redis client + cache helpers.

Redis is optional at runtime: if the server is unreachable, cache calls degrade
to no-ops (return None) rather than crashing — the system falls back to the DB
(source of truth). This keeps the scanner resilient.
"""

from __future__ import annotations

import json
from typing import Any

from app.core.config import get_settings
from app.core.logging import get_logger

_log = get_logger(__name__)

_redis = None
_available = True


async def get_redis():
    """Return the shared redis.asyncio client, or None if Redis is unavailable."""
    global _redis, _available
    if not _available:
        return None
    if _redis is None:
        try:
            import redis.asyncio as aioredis  # local import keeps import graph light

            s = get_settings()
            _redis = aioredis.from_url(s.redis_url, decode_responses=True)
            await _redis.ping()
            _log.info("redis.connected", url=s.redis_url)
        except Exception as exc:
            _available = False
            _redis = None
            _log.warning("redis.unavailable", error=str(exc))
    return _redis


async def cache_get(key: str) -> Any | None:
    r = await get_redis()
    if r is None:
        return None
    try:
        raw = await r.get(key)
        return json.loads(raw) if raw else None
    except Exception as exc:
        _log.warning("redis.get_failed", key=key, error=str(exc))
        return None


async def cache_set(key: str, value: Any, ttl_seconds: int = 60) -> None:
    r = await get_redis()
    if r is None:
        return
    try:
        await r.set(key, json.dumps(value, default=str), ex=ttl_seconds)
    except Exception as exc:
        _log.warning("redis.set_failed", key=key, error=str(exc))


async def publish(channel: str, message: dict[str, Any]) -> None:
    r = await get_redis()
    if r is None:
        return
    try:
        await r.publish(channel, json.dumps(message, default=str))
    except Exception as exc:
        _log.warning("redis.publish_failed", channel=channel, error=str(exc))


async def rate_limit_allow(key: str, limit: int, window_seconds: int = 60) -> bool:
    """Fixed-window counter. Returns False when the limit for this window is exceeded."""
    r = await get_redis()
    if r is None:
        return True  # no redis → don't throttle (provider backoff still applies)
    try:
        count = await r.incr(key)
        if count == 1:
            await r.expire(key, window_seconds)
        return count <= limit
    except Exception as exc:
        _log.warning("redis.ratelimit_failed", key=key, error=str(exc))
        return True


async def dispose_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()  # type: ignore[attr-defined]
        _redis = None
