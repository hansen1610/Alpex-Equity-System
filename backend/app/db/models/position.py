"""Open position model (PRD §20). One row per held instrument (paper-trading)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Position(Base):
    __tablename__ = "position"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    symbol: Mapped[str] = mapped_column(String(32), nullable=False)
    side: Mapped[str] = mapped_column(String(8), nullable=False, default="LONG")
    qty: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False, default=0)
    avg_price: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False, default=0)
    stop_loss: Mapped[float | None] = mapped_column(Numeric(19, 4), nullable=True)
    take_profit: Mapped[float | None] = mapped_column(Numeric(19, 4), nullable=True)
    opened_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
