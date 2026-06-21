"""ORM model registry. Importing this package registers all tables on ``Base.metadata``."""

from __future__ import annotations

from app.db.models.app_setting import AppSetting
from app.db.models.feature_snapshot import FeatureSnapshot
from app.db.models.instrument import IndexMembership, Instrument
from app.db.models.ohlcv import OHLCV
from app.db.models.portfolio_state import PortfolioState
from app.db.models.position import Position
from app.db.models.ranking import Ranking
from app.db.models.signal import Signal
from app.db.models.trade import Trade

__all__ = [
    "OHLCV",
    "AppSetting",
    "FeatureSnapshot",
    "IndexMembership",
    "Instrument",
    "PortfolioState",
    "Position",
    "Ranking",
    "Signal",
    "Trade",
]
