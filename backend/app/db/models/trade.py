"""Trade model (PRD §18/§20) — append-only execution log. TimescaleDB hypertable on ``ts``."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Trade(Base):
    __tablename__ = "trade"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    ts: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, primary_key=True)
    instrument_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    side: Mapped[str] = mapped_column(String(8), nullable=False)  # BUY | SELL
    qty: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    price: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    notional: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    realized_pnl: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False, default=0)
    reason: Mapped[str] = mapped_column(String(24), nullable=False, default="decision")
    source: Mapped[str] = mapped_column(String(16), nullable=False, default="paper")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
