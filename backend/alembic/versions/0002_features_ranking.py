"""feature_snapshot + ranking hypertables (Phase 2)

Revision ID: 0002_features_ranking
Revises: 0001_initial_schema
Create Date: 2026-06-16
"""
from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002_features_ranking"
down_revision: str | None = "0001_initial_schema"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "feature_snapshot",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("close", sa.Numeric(precision=19, scale=4), nullable=False),
        sa.Column("features", sa.dialects.postgresql.JSONB(), nullable=False),
        sa.Column("source", sa.String(length=32), nullable=False, server_default="features"),
        sa.Column("data_tier", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"], ["instrument.id"], ondelete="CASCADE",
            name=op.f("fk_feature_snapshot_instrument_id_instrument"),
        ),
        sa.PrimaryKeyConstraint("id", "ts", name=op.f("pk_feature_snapshot")),
        sa.UniqueConstraint("instrument_id", "ts", name="uq_feature_snapshot_inst_ts"),
    )
    op.execute("SELECT create_hypertable('feature_snapshot', 'ts', chunk_time_interval => INTERVAL '1 day');")

    op.create_table(
        "ranking",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("instrument_id", sa.BigInteger(), nullable=False),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("score", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("rank", sa.SmallInteger(), nullable=False),
        sa.Column("trend_direction", sa.String(length=16), nullable=False, server_default="neutral"),
        sa.Column("components", sa.dialects.postgresql.JSONB(), nullable=False),
        sa.Column("partial", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("ingested_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(
            ["instrument_id"], ["instrument.id"], ondelete="CASCADE",
            name=op.f("fk_ranking_instrument_id_instrument"),
        ),
        sa.PrimaryKeyConstraint("id", "ts", name=op.f("pk_ranking")),
        sa.UniqueConstraint("instrument_id", "ts", name="uq_ranking_inst_ts"),
    )
    op.execute("SELECT create_hypertable('ranking', 'ts', chunk_time_interval => INTERVAL '1 day');")


def downgrade() -> None:
    op.drop_table("ranking")
    op.drop_table("feature_snapshot")
