# ADR 0001 — Single monorepo

**Status:** accepted · **Date:** 2026-06-16

## Context
The platform spans backend (FastAPI + engines), ML (prediction models), and a future Next.js
frontend. The user wants Gitnexus to observe the *whole* architecture.

## Decision
Keep everything in one repo.

## Rationale
- Gitnexus builds **one** knowledge graph per repo; splitting fragments it and breaks cross-boundary
  `impact`/`context` (e.g. an engine change's blast radius on the API).
- Shared contracts (Pydantic DTOs → OpenAPI → typed frontend client) are trivial in one repo.
- One Docker Compose dev env, one CI pipeline, atomic cross-engine refactors.

## Consequences
- One team/one deploy boundary until a real reason to split appears (Phase 3+).
- Frontend lives under `frontend/` (placeholder now); backend under `backend/`.
