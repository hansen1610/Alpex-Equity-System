"""position + trade (hypertable) + portfolio_state (Phase 4)

Revision ID: 0004_portfolio
Revises: 0003_signal
Create Date: 2026-06-19
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004_portfolio"
down_revision: str | None = "0003_signal"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # position — one row per held instrument
    op.create_table(
        "position",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("side", sa.String(length=8), nullable=False, server_default="LONG"),
        sa.Column("qty", sa.Numeric(precision=19, scale=4), nullable=False, server_default="0"),
        sa.Column("avg_price", sa.Numeric(precision=19, scale=4), nullable=False, server_default="0"),
        sa.Column("stop_loss", sa.Numeric(precision=19, scale=4), nullable=True),
        sa.Column("take_profit", sa.Numeric(precision=19, scale=4), nullable=True),
        sa.Column("opened_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_position")),
        sa.UniqueConstraint("instrument_id", name=op.f("uq_position_instrument_id")),
    )

    # trade — append-only execution log (hypertable on ts)
    op.create_table(
        "trade",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("symbol", sa.String(length=32), nullable=False),
        sa.Column("side", sa.String(length=8), nullable=False),
        sa.Column("qty", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("price", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("notional", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("realized_pnl", sa.Numeric(precision=19, scale=4), nullable=False, server_default="0"),
        sa.Column("reason", sa.String(length=24), nullable=False, server_default="decision"),
        sa.Column("source", sa.String(length=16), nullable=False, server_default="paper"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", "ts", name=op.f("pk_trade")),
    )
    op.execute("SELECT create_hypertable('trade', 'ts', chunk_time_interval => INTERVAL '1 month');")

    # portfolio_state — single-row cash/capital tracker
    op.create_table(
        "portfolio_state",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("capital", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("cash", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_portfolio_state")),
    )


def downgrade() -> None:
    op.drop_table("portfolio_state")
    op.drop_table("trade")
    op.drop_table("position")
