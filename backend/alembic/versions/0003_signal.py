"""signal hypertable (Phase 3)

Revision ID: 0003_signal
Revises: 0002_features_ranking
Create Date: 2026-06-17
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003_signal"
down_revision: str | None = "0002_features_ranking"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "signal",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("model", sa.String(length=32), nullable=False),
        sa.Column("direction", sa.String(length=8), nullable=False),
        sa.Column("confidence", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("expected_return", sa.Numeric(precision=10, scale=6), nullable=False, server_default="0"),
        sa.Column("expected_risk", sa.Numeric(precision=10, scale=6), nullable=False, server_default="0"),
        sa.Column("data_tier", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"], ["instrument.id"], ondelete="CASCADE",
            name=op.f("fk_signal_instrument_id_instrument"),
        ),
        sa.PrimaryKeyConstraint("id", "ts", name=op.f("pk_signal")),
        sa.UniqueConstraint("instrument_id", "ts", "model", name="uq_signal_inst_ts_model"),
    )
    op.execute("SELECT create_hypertable('signal', 'ts', chunk_time_interval => INTERVAL '1 day');")


def downgrade() -> None:
    op.drop_table("signal")
