# ADR 0005 — Python 3.12 dedicated venv (default python is 3.15 alpha)

**Status:** accepted · **Date:** 2026-06-16

## Context
The machine's default `python` is **3.15.0a7 (alpha)**. The ML stack (`torch`, `xgboost`, `lightgbm`,
`scikit-learn`) ships no wheels for 3.15, so `pip install` of the `[ml]` extra would fail.

## Decision
- Pin `requires-python = ">=3.11,<3.13"` in `backend/pyproject.toml`.
- Use `py -3.12` to create the venv (`py -3.12 -m venv .venv`). Python 3.12.10 is installed.
- Keep the ML stack in an optional `[ml]` extra so Phase 1 install stays light.

## Consequences
- All dev/run commands target 3.12 (see `scripts/dev.sh`, `Makefile`, `CLAUDE.md`).
- The Docker image is `python:3.12-slim` — never 3.15.
- When a future stable 3.13/3.14 has full wheel coverage, this ADR can be revisited.
