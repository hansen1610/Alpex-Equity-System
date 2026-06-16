# Architecture

Single monorepo, one FastAPI app composed of `APIRouter`s per domain, with a strict one-way
layering so Gitnexus `check` finds **zero circular imports** and `impact` stays meaningful.

## Layering rule (import direction is one-way only)

```
api/  ──imports──>  engines/  ──imports──>  db/, providers/, schemas/
                                              └──>  core/   (config, logging, result, exceptions, units, redis, db)
```

- `core/` imports nothing app-level — it is the dependency root.
- `db/`, `providers/`, `schemas/` import only `core/`.
- `engines/<name>/` import `core/`, `db/`, `providers/`, `schemas/`, **and other engines ONLY via a
  narrow Protocol contract** declared in `schemas/` or `engines/_engine_base.py` — never a concrete
  service class.
- `api/` routers are thin: parse request → call engine service → return DTO. They never import
  `db/models` directly (go through `db/repositories/`).
- Pipeline order (scan → features → rank → predict → consensus → decision → risk → size → execute)
  lives **only** in an orchestrator (`workers/` or `engines/decision`), never in engine-to-engine imports.

## Engines (PRD §9–§22) — `backend/app/engines/`
`market_intelligence`, `scanner`, `features` (+ pure `indicators/`), `ranking`, `prediction`
(+ `registry`), `consensus`, `decision`, `risk` (+ `limits`, `policy`), `sizing`, `execution`
(+ `base` Broker protocol, `paper_broker`), `fibonacci` (+ `levels`), `nlp_news`, `portfolio`,
`evaluation`. All listed in [`engines/registry.py`](../backend/app/engines/registry.py).

Phase 1 status: `risk` is first-class (real limits + lock gate); `features/indicators/{ema,rsi}`
are real & pure; everything else is a typed stub with real config/interfaces.

## Data layer — `backend/app/db/`
SQLAlchemy 2.0 **async** (`postgresql+asyncpg`) + Alembic (async `env.py`) + TimescaleDB.
Hypertables: `ohlcv` (7-day chunks), plus (later) `feature_snapshot`, `ranking`, `signal`, `trade`,
`evaluation_daily`. Relational: `instrument`, `index_membership`, `model`, `risk_state`, `position`,
`news_item`. See the [initial migration](../backend/alembic/versions/0001_initial_schema.py).

Redis: latest-quote/universe/feature caches, provider rate-limit, and pub/sub channels
(`alpex:scanner:update`, `alpex:ranking:update`). Redis is **optional** — if unreachable, cache calls
degrade to no-ops and the system falls back to the DB (source of truth).

## Providers — `backend/app/providers/`
`MarketDataProvider` Protocol (`base.py`); `YFinanceProvider` (Tier 3); `registry.py` factory;
`governance.py` tier rules. A provider **never raises** on missing/throttled data — it returns a
`Result` with the right status. New providers (BEI, broker) plug in by implementing the Protocol.

## Anti-hallucination spine — `backend/app/core/result.py`
`Result[T]` with `ResultStatus ∈ {OK, NO_TRADE, WAIT, INSUFFICIENT_DATA, DATA_CONFLICT, TRADING_LOCK}`.
Every engine and provider returns it, so "no data" is an explicit, typed value, never a `None`/float
that downstream code could misread as a signal. Hard blockers: `INSUFFICIENT_DATA`, `DATA_CONFLICT`,
`TRADING_LOCK`.

## Observability
structlog (JSON in paper/prod, console in dev); `/health` + `/health/ready` + `/engines`;
OpenTelemetry is stubbed for later.
