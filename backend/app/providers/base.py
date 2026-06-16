"""MarketDataProvider protocol — the data edge abstraction (PRD §6, §8).

A provider never raises on missing/throttled/conflicting data. It returns a
:class:`app.core.result.Result` carrying the appropriate status. This is the
anti-hallucination boundary: bad data becomes an explicit ``INSUFFICIENT_DATA``
/ ``WAIT`` / ``DATA_CONFLICT`` rather than an exception or a fabricated value.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol, runtime_checkable

from app.core.result import Result
from app.schemas.marketdata import (
    DataTier,
    InstrumentMeta,
    InstrumentRef,
    Interval,
    OHLCVBar,
    Quote,
    Universe,
)


@dataclass(frozen=True, slots=True)
class HealthStatus:
    healthy: bool
    detail: str = ""
    last_ok: datetime | None = None


@runtime_checkable
class MarketDataProvider(Protocol):
    """Structural contract. BEI / broker providers implement this with zero engine changes."""

    name: str
    data_tier: DataTier

    async def list_universe(self, index: Universe) -> Result[list[InstrumentRef]]:
        """Known constituents of an index. Providers that can't expose this return INSUFFICIENT_DATA."""
        ...

    async def get_history(
        self,
        symbol: str,
        *,
        interval: Interval = Interval.D1,
        period: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> Result[list[OHLCVBar]]:
        ...

    async def get_quote(self, symbol: str) -> Result[Quote]:
        ...

    async def get_metadata(self, symbol: str) -> Result[InstrumentMeta]:
        ...

    async def healthcheck(self) -> HealthStatus:
        ...
