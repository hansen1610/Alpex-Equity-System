"""Ranking model — TimescaleDB hypertable storing 0-100 scores per cycle."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Ranking(Base):
    """A ranked score per symbol per scan cycle. Hypertable on ``ts``."""

    __tablename__ = "ranking"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, primary_key=True)
    score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)  # 0-100
    rank: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    trend_direction: Mapped[str] = mapped_column(String(16), nullable=False, default="neutral")
    components: Mapped[dict] = mapped_column(JSONB, nullable=False)
    partial: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
