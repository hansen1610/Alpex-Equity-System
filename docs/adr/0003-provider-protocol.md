# ADR 0003 — MarketDataProvider Protocol (structural, not abstract base)

**Status:** accepted · **Date:** 2026-06-16

## Context
Phase 1 uses Yahoo Finance (Tier 3). Later we add a broker (Phase 6) and/or a BEI feed (Tier 1). We
must not let engine code depend on a specific data source.

## Decision
Define `MarketDataProvider` as a `typing.Protocol` (`backend/app/providers/base.py`). Providers
implement it structurally; `registry.py` selects one via `config.data_provider`. Every method returns
`Result[...]` — a provider never raises on missing/throttled/conflicting data.

## Consequences
- Adding `BeiProvider`/`BrokerProvider` touches only `registry.py`; engines and the API are unchanged.
- Tier rules (PRD §6–§8) live in `governance.py`: Tier-3-only signals cap at WATCHLIST and never
  alone drive auto-execution.
- Honesty enforced at the edge: `YFinanceProvider.list_universe()` returns `INSUFFICIENT_DATA` because
  yfinance cannot enumerate an index — it never fabricates a constituent list.
