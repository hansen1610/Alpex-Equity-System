"""Portfolio state — single-row cash/capital tracker (PRD §20)."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Integer, Numeric, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class PortfolioState(Base):
    """Row id=1 holds the paper account's capital + cash balance."""

    __tablename__ = "portfolio_state"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    capital: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    cash: Mapped[float] = mapped_column(Numeric(19, 4), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )
