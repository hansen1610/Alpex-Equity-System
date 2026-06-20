#!/usr/bin/env bash
# Dev helper (Git Bash on Windows — `make` is not installed here).
# Usage: bash scripts/dev.sh <command>
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PY="${PYTHON:-py -3.12}"
VENV=".venv"
PIP="$VENV/Scripts/pip.exe"
PY_BIN="$VENV/Scripts/python.exe"

cmd="${1:-help}"
case "$cmd" in
  venv)     $PY -m venv "$VENV" ;;
  install)  $PY -m venv "$VENV" 2>/dev/null || true; "$PIP" install -e "backend[dev]" ;;
  up)       docker compose up -d ;;
  down)     docker compose down ;;
  migrate)  (cd backend && "$PY_BIN" -m alembic upgrade head) ;;
  seed)     "$PY_BIN" scripts/seed.py ;;
  run)      (cd backend && "$PY_BIN" -m uvicorn app.main:app --reload --port 8000) ;;
  test)     "$PY_BIN" -m pytest "${@:2}" ;;
  lint)     "$PY_BIN" -m ruff check backend; "$PY_BIN" -m mypy backend/app ;;
  analyze)  npx -y gitnexus@latest analyze --embeddings --skills ;;
  reindex)  npx -y gitnexus@latest analyze --embeddings --skills ;;
  gn-status) npx -y gitnexus@latest status ;;
  gn-impact) npx -y gitnexus@latest impact "${2:-}" ;;
  gn-changes) npx -y gitnexus@latest detect-changes ;;
  start-all)
    docker compose up -d postgres redis
    "$PY_BIN" -m uvicorn app.main:app --app-dir backend --port 8000 --reload \
      > /tmp/alpex_backend.log 2>&1 &
    echo "backend -> http://localhost:8000  (log: /tmp/alpex_backend.log)"
    (cd frontend && npm run dev > /tmp/alpex_frontend.log 2>&1 &)
    echo "frontend -> http://localhost:3000  (log: /tmp/alpex_frontend.log)"
    echo "open http://localhost:3000 — keep this terminal open so servers stay alive"
    ;;
  help|*)
    cat <<EOF
Alpex dev commands (run from repo root):
  bash scripts/dev.sh venv        # create Python 3.12 venv
  bash scripts/dev.sh install     # install backend deps into venv
  bash scripts/dev.sh up          # docker compose up -d (postgres + redis)
  bash scripts/dev.sh migrate     # alembic upgrade head
  bash scripts/dev.sh seed        # load data/seed/*.csv
  bash scripts/dev.sh run         # uvicorn (hot reload on :8000)
  bash scripts/dev.sh test        # pytest [extra args]
  bash scripts/dev.sh lint        # ruff + mypy
  bash scripts/dev.sh analyze     # gitnexus analyze (prebuilt tree-sitter — no compiler needed)
  bash scripts/dev.sh start-all   # DB + backend (:8000) + frontend (:3000) — keep terminal open
  bash scripts/dev.sh gn-status   # gitnexus index status
  bash scripts/dev.sh gn-impact S # gitnexus blast radius for symbol S
  bash scripts/dev.sh gn-changes  # gitnexus graph delta
EOF
    ;;
esac
