"""ORM model registry. Importing this package registers all tables on ``Base.metadata``."""

from __future__ import annotations

from app.db.models.instrument import IndexMembership, Instrument
from app.db.models.ohlcv import OHLCV

__all__ = ["OHLCV", "IndexMembership", "Instrument"]
