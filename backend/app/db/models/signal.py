"""Signal model — per-model predictions (PRD §13). TimescaleDB hypertable on ``ts``."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    BigInteger,
    DateTime,
    ForeignKey,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Signal(Base):
    """One model's prediction for one symbol at one timestamp."""

    __tablename__ = "signal"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False
    )
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, primary_key=True)
    model: Mapped[str] = mapped_column(String(32), nullable=False)
    direction: Mapped[str] = mapped_column(String(8), nullable=False)  # BUY|SELL|HOLD|NO_TRADE
    confidence: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    expected_return: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False, default=0)
    expected_risk: Mapped[float] = mapped_column(Numeric(10, 6), nullable=False, default=0)
    data_tier: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    __table_args__ = (UniqueConstraint("instrument_id", "ts", "model", name="uq_signal_inst_ts_model"),)
