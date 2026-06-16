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
before → `context`/`impact` (blast radius); after → `detect_changes` + confirm no new cycles.
Circular-import safety = successful Python import of `app.main` (a runtime cycle raises ImportError)
plus the MCP `check` tool. CLI offers `analyze`/`impact`/`context`/`cypher`/`detect-changes`/`status`.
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
| Gitnexus status | `npm run gn-status` |
| Gitnexus blast radius | `npm run gn-impact -- <symbol>` |

<!-- gitnexus:start -->
# GitNexus — Code Intelligence

This project is indexed by GitNexus as **Alpex Equity system** (1016 symbols, 1447 relationships, 19 execution flows). Use the GitNexus MCP tools to understand code, assess impact, and navigate safely.

> Index stale? Run `node .gitnexus/run.cjs analyze` from the project root — it auto-selects an available runner. No `.gitnexus/run.cjs` yet? `npx gitnexus analyze` (npm 11 crash → `npm i -g gitnexus`; #1939).

## Always Do

- **MUST run impact analysis before editing any symbol.** Before modifying a function, class, or method, run `impact({target: "symbolName", direction: "upstream"})` and report the blast radius (direct callers, affected processes, risk level) to the user.
- **MUST run `detect_changes()` before committing** to verify your changes only affect expected symbols and execution flows. For regression review, compare against the default branch: `detect_changes({scope: "compare", base_ref: "main"})`.
- **MUST warn the user** if impact analysis returns HIGH or CRITICAL risk before proceeding with edits.
- When exploring unfamiliar code, use `query({query: "concept"})` to find execution flows instead of grepping. It returns process-grouped results ranked by relevance.
- When you need full context on a specific symbol — callers, callees, which execution flows it participates in — use `context({name: "symbolName"})`.

## Never Do

- NEVER edit a function, class, or method without first running `impact` on it.
- NEVER ignore HIGH or CRITICAL risk warnings from impact analysis.
- NEVER rename symbols with find-and-replace — use `rename` which understands the call graph.
- NEVER commit changes without running `detect_changes()` to check affected scope.

## Resources

| Resource | Use for |
|----------|---------|
| `gitnexus://repo/Alpex Equity system/context` | Codebase overview, check index freshness |
| `gitnexus://repo/Alpex Equity system/clusters` | All functional areas |
| `gitnexus://repo/Alpex Equity system/processes` | All execution flows |
| `gitnexus://repo/Alpex Equity system/process/{name}` | Step-by-step execution trace |

## CLI

| Task | Read this skill file |
|------|---------------------|
| Understand architecture / "How does X work?" | `.claude/skills/gitnexus/gitnexus-exploring/SKILL.md` |
| Blast radius / "What breaks if I change X?" | `.claude/skills/gitnexus/gitnexus-impact-analysis/SKILL.md` |
| Trace bugs / "Why is X failing?" | `.claude/skills/gitnexus/gitnexus-debugging/SKILL.md` |
| Rename / extract / split / refactor | `.claude/skills/gitnexus/gitnexus-refactoring/SKILL.md` |
| Tools, resources, schema reference | `.claude/skills/gitnexus/gitnexus-guide/SKILL.md` |
| Index, status, clean, wiki CLI commands | `.claude/skills/gitnexus/gitnexus-cli/SKILL.md` |

<!-- gitnexus:end -->
