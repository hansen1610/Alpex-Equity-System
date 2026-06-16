# ──────────────────────────────────────────────────────────────
# Alpex Equity System — canonical entrypoints.
# NOTE: `make` is NOT installed on this Windows machine by default.
# Use the equivalent `npm run ...` scripts in package.json, or the
# `scripts/*.sh` helpers (run in Git Bash). This Makefile documents
# the same commands for make-equipped environments.
# ──────────────────────────────────────────────────────────────

PY      ?= py -3.12
VENV    ?= .venv
PIP     := $(VENV)/Scripts/pip.exe

.PHONY: help install venv up down test lint format analyze reindex gn-check gn-changes

help:           ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "}{printf "  %-14s %s\n", $$1, $$2}'

venv:           ## Create Python 3.12 virtualenv
	$(PY) -m venv $(VENV)

install: venv   ## Install backend deps (dev) into venv
	$(PIP) install -e "backend[dev]"

up:             ## Start postgres + redis + backend (docker compose)
	docker compose up -d

down:           ## Stop the stack
	docker compose down

test:           ## Run pytest
	$(VENV)/Scripts/pytest.exe

lint:           ## ruff + mypy
	$(VENV)/Scripts/ruff.exe check backend && $(VENV)/Scripts/mypy.exe backend/app

format:         ## ruff format
	$(VENV)/Scripts/ruff.exe format backend

analyze:        ## Gitnexus: index the repo into the knowledge graph
	npx -y gitnexus@latest analyze --embeddings --skills

reindex:        ## Gitnexus: re-analyze after significant changes
	npx -y gitnexus@latest analyze --embeddings --skills

gn-check:       ## Gitnexus: detect circular imports (MUST be zero)
	npx -y gitnexus@latest check

gn-changes:     ## Gitnexus: show graph delta since last analyze
	npx -y gitnexus@latest detect-changes
