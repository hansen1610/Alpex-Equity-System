# ADR 0002 — Async SQLAlchemy 2.0 + TimescaleDB

**Status:** accepted · **Date:** 2026-06-16

## Context
The scanner polls every 1 minute and publishes via Redis pub/sub; FastAPI is async-native. Market
data is append-mostly time-series.

## Decision
- SQLAlchemy 2.0 **async** with the `asyncpg` driver.
- Alembic with an async `env.py` (`connection.run_sync(do_run_migrations)`).
- TimescaleDB (`timescale/timescaledb:latest-pg16`). `ohlcv` (and later `ranking`, `signal`, `trade`)
  become hypertables via `create_hypertable(...)` in the initial migration.
- Money columns are `NUMERIC(19,4)`, never `float`.

## Consequences
- Alembic has slightly more ceremony (async env wiring) — standard pattern, validated.
- Uses only TimescaleDB **Community** features (hypertables, compression, retention, continuous
  aggregates) — no Enterprise dependency.
