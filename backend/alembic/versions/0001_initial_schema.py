"""initial schema: instrument, index_membership, ohlcv (TimescaleDB hypertable)

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Belt-and-braces (the compose init.sql also creates it).
    op.execute("CREATE EXTENSION IF NOT EXISTS timescaledb;")

    op.create_table(
        "instrument",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("exchange", sa.String(length=16), nullable=False),
        sa.Column("name", sa.String(length=256), nullable=True),
        sa.Column("sector", sa.String(length=64), nullable=True),
        sa.Column("listing_tier", sa.String(length=32), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_instrument")),
        sa.UniqueConstraint("symbol", name=op.f("uq_instrument_symbol")),
    )

    op.create_table(
        "index_membership",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("index_name", sa.String(length=32), nullable=False),
        sa.Column("as_of", sa.Date(), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"], ["instrument.id"], ondelete="CASCADE", name=op.f("fk_index_membership_instrument_id_instrument")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_index_membership")),
    )
    op.create_index("ix_index_membership_index_asof", "index_membership", ["index_name", "as_of"])
    op.create_index("ix_index_membership_instrument", "index_membership", ["instrument_id"])

    op.create_table(
        "ohlcv",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("granularity", sa.String(length=8), nullable=False, server_default="1d"),
        sa.Column("open", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("high", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("low", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("close", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("volume", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("value", sa.Numeric(precision=19, scale=4), nullable=True),
        sa.Column("source", sa.String(length=32), nullable=False, server_default="unknown"),
        sa.Column("data_tier", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"], ["instrument.id"], ondelete="CASCADE", name=op.f("fk_ohlcv_instrument_id_instrument")
        ),
        sa.PrimaryKeyConstraint("id", "ts", name=op.f("pk_ohlcv")),
        sa.UniqueConstraint("instrument_id", "granularity", "ts", name="uq_ohlcv_inst_gran_ts"),
    )
    op.create_index("ix_ohlcv_ts", "ohlcv", ["ts"])

    # Make ohlcv a TimescaleDB hypertable partitioned by time (7-day chunks).
    op.execute("SELECT create_hypertable('ohlcv', 'ts', chunk_time_interval => INTERVAL '7 days');")


def downgrade() -> None:
    op.drop_index("ix_ohlcv_ts", table_name="ohlcv")
    op.drop_table("ohlcv")
    op.drop_index("ix_index_membership_instrument", table_name="index_membership")
    op.drop_index("ix_index_membership_index_asof", table_name="index_membership")
    op.drop_table("index_membership")
    op.drop_table("instrument")
