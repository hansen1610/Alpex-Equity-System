# Alpex Equity System

**Indonesian (IDX / Bursa Efek Indonesia) AI equity trading platform.** Paper-trading only
until the PRD's 60-day validation gate (PRD §26). Source of truth: [`docs/prd/PRD.md`](docs/prd/PRD.md).

> Capital preservation first. Risk before return. No trade is a valid decision.
> Every decision must be explainable. Never invent data.

---

## What this is (Phase 1)

A greenfield monorepo implementing the PRD architecture end-to-end, with **Phase 1 (Market Data)
fully working**: Yahoo Finance (`yfinance`, `.JK` tickers) → TimescaleDB → FastAPI, observed by
**Gitnexus** as the active code-structure analyst. The other 13 engines exist as typed stubs with
real interfaces/config (so Gitnexus indexes the whole architecture now and fills in incrementally).

```
api/  ──>  engines/  ──>  db/, providers/, schemas/  ──>  core/   (one-way, acyclic)
```

## Quickstart (Windows / Git Bash)

```bash
# 0. prerequisites
py -3.12 -m venv .venv                        # Python 3.12 (default `python` is 3.15 alpha — unusable for ML)
.venv/Scripts/pip install -e "backend[dev]"   # backend deps
cp .env.example .env                          # then edit if needed

# 1. stack + schema + universe
docker compose up -d                          # TimescaleDB (pg16) + Redis
bash scripts/dev.sh migrate                   # alembic upgrade head (creates ohlcv hypertable)
bash scripts/dev.sh seed                      # load data/seed/{LQ45,IDX80,Kompas100}.csv

# 2. run + test
bash scripts/dev.sh run                       # uvicorn on http://localhost:8000 (docs at /docs)
bash scripts/dev.sh test                      # pytest (unit + network-gated smoke)

# 3. observe with Gitnexus (needs VS Build Tools for tree-sitter — see below)
bash scripts/dev.sh analyze                   # gitnexus analyze --embeddings --skills
bash scripts/dev.sh gn-check                  # circular-import check — MUST be 0
```

> `make` is **not** installed on this machine → use `bash scripts/dev.sh <cmd>` or the
> equivalent `npm run ...` scripts. A `Makefile` documents the same commands for other envs.

### ⚠️ Two environment blockers
1. **Python**: use `py -3.12`. The default `python` is 3.15 alpha — the ML stack (torch/xgboost/
   lightgbm) has no wheels for it. See [docs/adr/0005-python-312-venv.md](docs/adr/0005-python-312-venv.md).
2. **Gitnexus `analyze`**: compiles native tree-sitter grammars via node-gyp, which needs MSVC
   (`cl.exe`). Install **"Build Tools for Visual Studio 2022" → "Desktop development with C++"**,
   or run `analyze` from a *"x64 Native Tools Command Prompt for VS 2022"*.

## Key APIs (Phase 1)
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/health/ready` | DB + Redis readiness |
| GET | `/api/v1/engines` | each engine's healthcheck (stub vs implemented) |
| GET | `/api/v1/marketdata/universe?index=LQ45` | seeded constituents |
| GET | `/api/v1/marketdata/{symbol}/history?interval=1d&period=1mo` | OHLCV (DB-cached, provider-backfilled) |
| GET | `/api/v1/marketdata/{symbol}/quote` | latest quote |

## Architecture
See [`docs/architecture.md`](docs/architecture.md). The anti-hallucination spine is
[`app/core/result.py`](backend/app/core/result.py) — every engine and provider returns a
`Result[...]` carrying `OK | NO_TRADE | WAIT | INSUFFICIENT_DATA | DATA_CONFLICT | TRADING_LOCK`,
so missing/bad/stale data becomes an explicit value, never a silent `None`.

## Gitnexus observation loop
See [`docs/gitnexus-loop.md`](docs/gitnexus-loop.md). Registered as a stdio MCP server in
[`.mcp.json`](.mcp.json). Per engine: before → `context`/`impact`; after → **`check` must be 0
circular imports**, then `context`/`detect_changes`.

## Roadmap
0. Resolve Python 3.12 venv + VS Build Tools.
1. ✅ Full scaffold (this commit).
2. ✅ Phase 1 — Market Data.
3. Phase 2 — features + ranking + evaluation.
4. Phase 3 — prediction + consensus + risk (paper).
5. Phase 4 — execution (paper broker) + dashboard API + Next.js frontend.
6. Phase 5 — 60-day paper validation gate; only then consider live.

## Data governance (PRD §6–§8)
Tier 1 (BEI) > Tier 2 (Yahoo/Google) > Tier 3 (research/yfinance) > Tier 4 (news/intel).
yfinance is **Tier 3 (unverified)**: a Tier-3-only signal caps at WATCHLIST, never CANDIDATE, and
never alone drives auto-execution. The `data/seed/*.csv` universes are STARTER reference data —
refresh against official IDX lists before any real use.
