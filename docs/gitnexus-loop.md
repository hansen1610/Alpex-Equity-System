# Gitnexus observation loop

Gitnexus indexes the repo into a knowledge graph and exposes MCP tools over stdio (registered in
[`.mcp.json`](../.mcp.json)): `context`, `impact`, `query`/`search`, `check`, `detect_changes`,
`cypher`, `trees`. We use it as the **active structure observer & analyst** — the whole reason this
monorepo is scaffolded before engines are filled in.

## Commands
```bash
bash scripts/dev.sh analyze      # gitnexus analyze (first/full index; --embeddings --skills optional)
bash scripts/dev.sh reindex      # re-analyze after significant changes
bash scripts/dev.sh gn-status    # index status / freshness for current repo
bash scripts/dev.sh gn-impact S  # blast radius of symbol S  (e.g. gn-impact get_history)
bash scripts/dev.sh gn-changes   # graph delta since last analyze
# via MCP (in a Claude Code session): tools context, impact, query, search, check, detect_changes, cypher
```
> gitnexus 1.6.7 ships **prebuilt** tree-sitter grammars — no MSVC/`cl.exe` needed (verified: `analyze`
> succeeded on this machine). The CLI exposes `analyze`/`impact`/`context`/`cypher`/`detect-changes`/
> `status`. Circular-import detection (`check`) is an **MCP** tool, not a CLI command.

## Per-engine checklist
**Before** implementing engine `X`:
1. `gitnexus context EngineX` — confirm it resolves to the current stub; inspect inbound/outbound edges.
2. `gitnexus impact <interface-symbol>` — verify blast radius before editing shared interfaces.

**After** implementing engine `X`:
3. Confirm **no circular imports**: `python -c "import app.main"` must succeed (a runtime cycle raises
   ImportError), and/or run the MCP `check` tool. The one-way layering rule (architecture.md) keeps this
   true by construction.
4. `gitnexus context EngineX` — confirm new inbound callers (router/orchestrator) and outbound deps
   (core, schemas, db) are as intended.
5. `gitnexus detect_changes` — sanity-check the delta; no unrelated modules should have changed.
6. Commit. A `post-commit` hook may run `detect_changes` (cheap delta).
7. `reindex` only if you added/removed many files or touched `providers/`/`core/`/cross-engine interfaces.

## Reindex cadence
- Full `analyze --embeddings --skills`: only on significant changes (after scaffold, after each engine,
  after touching `providers/`/`core/`, around Alembic model changes).
- Lightweight `detect_changes`: cheap; safe to run often. Do **not** auto-analyze on every save (slow).

## Coupling risks Gitnexus guards against (→ ADRs)
- An engine importing another engine's **concrete** service → use a Protocol contract instead.
- `api/` importing `db/models` directly → must go through `db/repositories/`.
- `core/` importing anything app-level → forbidden (core is the dependency root).
- Circular `schemas ↔ engines` → schemas must stay engine-agnostic DTOs.

When `gitnexus check` finds a cycle, the fix is almost always: move the shared type into `schemas/`
or introduce a Protocol in `engines/_engine_base.py`, and have the orchestrator in `workers/` own the
dependency.
