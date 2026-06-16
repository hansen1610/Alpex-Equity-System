-- Runs once on first DB init (docker-entrypoint-initdb.d).
-- Belt-and-braces: Alembic's first migration also issues this idempotently.
CREATE EXTENSION IF NOT EXISTS timescaledb;
