# Alpex Equity System — Claude Code Guide

## What this is
Indonesian (IDX / Bursa Efek Indonesia) AI equity trading platform. Paper-trading only
until the PRD's 60-day validation gate. Source of truth for requirements: `docs/prd/`.

## Critical rules (from PRD — non-negotiable)
- **Capital preservation first / risk before return.** No trade is a valid decision.
- **Anti-hallucination: NEVER invent data.** Missing/garbage/stale data must surface as one of:
  `NO_TRADE`, `WAIT`, `INSUFFICIENT_DATA`, `DATA_CONFLICT`, `TRADING_LOCK`. Every engine and
  provider returns `core.result.Result[...]` — no bare floats/None that downstream code reads as a signal.
- **Data governance tiers:** Tier 1 (BEI) > Tier 2 (Yahoo/Google) > Tier 3 (Kaggle/research) > Tier 4
  (TradingView/Stockbit/news). Higher tier wins; unresolved conflict → `DATA_CONFLICT` → no trade.
- **Consensus:** min 3 models agree; <75 NO_TRADE, 75–85 WATCHLIST, >85 CANDIDATE.
- **Risk envelope:** 0.5–1% per trade, 2% daily / 5% weekly / 10% max drawdown, 20% max exposure → `TRADING_LOCK`.
- **yfinance is Tier 3 (unverified):** a Tier-3-only signal caps at WATCHLIST, never CANDIDATE,
  and never alone drives auto-execution.

## Architecture (one-way layering — keep acyclic)
```
api/  ──>  engines/  ──>  db/, providers/, schemas/  ──>  core/
```
- `core/` imports nothing app-level (dependency root).
- Engines do NOT import each other directly — pipeline order lives only in an orchestrator
  (`workers/` or `engines/decision/service.py`); cross-engine deps go through Protocol contracts.
- `api/` routers are thin; never import `db/models` directly (go through `db/repositories/`).

## Gitnexus = active structure observer
`.mcp.json` registers Gitnexus (stdio). Per-engine loop (`docs/gitnexus-loop.md`):
before → `context`/`impact`; after → **`check` must report 0 circular imports**, then `context`/`detect_changes`.
Commands: `npm run analyze` (index), `npm run reindex`, `npm run gn-check`, `npm run gn-changes`.
> First `analyze` compiles native tree-sitter grammars → needs MSVC (`cl.exe`). Install
> "Build Tools for Visual Studio 2022" C++ workload, or run from a "x64 Native Tools Command Prompt for VS 2022".

## Environment
- Python: use **`py -3.12`** (default `python` is 3.15 alpha — ML stack has no wheels). venv: `py -3.12 -m venv .venv`.
- `make` is NOT installed → use `npm run ...` or `scripts/*.sh` (Git Bash).
- Stack: `docker compose up -d` → TimescaleDB (pg16) + Redis + backend (hot-reload on :8000).
- Alembic (async): `alembic upgrade head` — run from `backend/` with venv active.

## Commands (run from repo root, venv active)
| Task | Command |
|---|---|
| Install backend (dev) | `py -3.12 -m venv .venv && .venv/Scripts/pip install -e backend[dev]` |
| Start stack | `docker compose up -d` |
| Run migrations | `cd backend && alembic upgrade head` |
| Run server | `uvicorn app.main:app --reload --app-dir backend` |
| Tests | `pytest` (from repo root) |
| Gitnexus index | `npm run analyze` |
| Gitnexus check | `npm run gn-check` |
