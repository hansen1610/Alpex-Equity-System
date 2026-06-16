"""OHLCV model — a TimescaleDB hypertable on ``ts``."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class OHLCV(Base):
    """Time-series bar store. Becomes a hypertable via the initial Alembic migration."""

    __tablename__ = "ohlcv"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, primary_key=True)
    granularity: Mapped[str] = mapped_column(String(8), nullable=False, default="1d")
    open: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    high: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    low: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    close: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    volume: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    value: Mapped[float | None] = mapped_column(Numeric(19, 4), nullable=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False, default="unknown")
    data_tier: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("instrument_id", "granularity", "ts", name="uq_ohlcv_inst_gran_ts"),
        Index("ix_ohlcv_ts", "ts"),
    )
