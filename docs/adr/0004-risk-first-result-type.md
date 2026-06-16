# ADR 0004 — Risk-first Result[T] type as the anti-hallucination spine

**Status:** accepted · **Date:** 2026-06-16

## Context
PRD §8 (anti-hallucination) and §16 (risk first) require that missing/bad/stale data never silently
becomes a tradeable signal. The allowed responses are `NO_TRADE`, `WAIT`, `INSUFFICIENT_DATA`,
`DATA_CONFLICT`, `TRADING_LOCK`.

## Decision
Every engine and provider returns `Result[T]` (`backend/app/core/result.py`) carrying a
`ResultStatus`. The risk engine (`engines/risk`) is first-class from Phase 1: real `RiskLimits`
loaded from config (PRD §16 envelope) and a `can_trade()` gate that returns `TRADING_LOCK` when any
limit is breached.

## Consequences
- No code path returns a bare `float`/`None` that downstream treats as a value — the type forces
  handling of the non-OK cases.
- Hard blockers (`INSUFFICIENT_DATA`, `DATA_CONFLICT`, `TRADING_LOCK`) halt the pipeline explicitly.
- News/sentiment (PRD §21) can never override risk gating — it can only contribute to AI confidence.
