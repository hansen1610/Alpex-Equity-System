"""Instrument + index-membership models (relational)."""

from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Instrument(Base):
    __tablename__ = "instrument"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    symbol: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)  # e.g. BBCA.JK
    exchange: Mapped[str] = mapped_column(String(16), nullable=False, default="IDX")
    name: Mapped[str | None] = mapped_column(String(256), nullable=True)
    sector: Mapped[str | None] = mapped_column(String(64), nullable=True)
    listing_tier: Mapped[str | None] = mapped_column(String(32), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    memberships: Mapped[list[IndexMembership]] = relationship(back_populates="instrument")


class IndexMembership(Base):
    """Which index(es) an instrument belongs to, as-of a date (universe changes over time)."""

    __tablename__ = "index_membership"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    instrument_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False
    )
    index_name: Mapped[str] = mapped_column(String(32), nullable=False)  # LQ45 | IDX80 | KOMPAS100
    as_of: Mapped[date] = mapped_column(Date, nullable=False)

    instrument: Mapped[Instrument] = relationship(back_populates="memberships")

    __table_args__ = (
        Index("ix_index_membership_index_asof", "index_name", "as_of"),
        Index("ix_index_membership_instrument", "instrument_id"),
    )
