"""ORM model registry. Importing this package registers all tables on ``Base.metadata``."""

from __future__ import annotations

from app.db.models.feature_snapshot import FeatureSnapshot
from app.db.models.instrument import IndexMembership, Instrument
from app.db.models.ohlcv import OHLCV
from app.db.models.ranking import Ranking
from app.db.models.signal import Signal

__all__ = ["OHLCV", "FeatureSnapshot", "IndexMembership", "Instrument", "Ranking", "Signal"]
