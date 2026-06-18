# Alpex Dashboard (Next.js + React)

The PRD §23 dashboard for the Alpex Equity System — a Next.js 16 / React 19 / Tailwind v4 app
wired to the FastAPI backend (12 typed endpoints). Paper-trading only.

## Run

```bash
# 1. backend on :8000 (from repo root)
docker compose up -d postgres redis
bash scripts/dev.sh migrate && bash scripts/dev.sh run      # or: uvicorn app.main:app --app-dir backend --port 8000

# 2. frontend on :3000
cd frontend
npm install
npm run dev          # http://localhost:3000   (CORS is * in dev)
```

Build / lint: `npm run build`, `npm run lint`.

## Environment

- `frontend/.env.local` → `NEXT_PUBLIC_API_URL=http://localhost:8000`
- (template: `frontend/.env.example`)

## Pages

- `/` — Market Dashboard: system health, engine manifest, top-ranked stocks (`GET /rankings`),
  trade-performance metrics (`POST /evaluation`), Run Scan / Train Models actions, Portfolio placeholder (Phase 4).
- `/stock/[symbol]` — per-stock AI Decision (`GET /decision/{symbol}`), Consensus, per-model
  Predictions, and Market Regime features (`GET /features/{symbol}`).

`lib/api.ts` is the typed client; `lib/format.ts` has coloring/format helpers.

## Google Stitch (AI UI design) — optional, manual setup

Stitch (`https://stitch.googleapis.com/mcp`) generates UI designs via MCP. It is loaded at
Claude Code startup, so the key is stored as an env var (never committed). To enable:

1. `.mcp.json` (project root) — add inside `mcpServers`:
   ```jsonc
   "stitch": { "type": "http", "url": "https://stitch.googleapis.com/mcp",
               "headers": { "X-Goog-Api-Key": "${STITCH_API_KEY}" } }
   ```
2. `.env` (gitignored, project root) — `STITCH_API_KEY=<your key>`
3. `export STITCH_API_KEY=<your key>` in the shell that launches Claude Code.
4. Restart Claude Code → Stitch tools become available to redesign/polish dashboard sections.

> The key must stay out of git. Rotate it in Google AI Studio if ever exposed.
