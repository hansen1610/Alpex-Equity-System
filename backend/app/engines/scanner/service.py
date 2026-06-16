"""Market scanner (PRD §10). Scans LQ45/IDX80/Kompas100 every 1 minute."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import StubEngine
from app.schemas.marketdata import Universe

# Fields collected per candidate (PRD §10).
SCAN_FIELDS = (
    "price",
    "volume",
    "liquidity",
    "trend",
    "momentum",
    "volatility",
    "relative_strength",
)

TARGET_INDICES = (Universe.LQ45, Universe.IDX80, Universe.KOMPAS100)


class ScannerEngine(StubEngine):
    name = "scanner"

    async def scan(self, index: Universe) -> Result[list[dict]]:
        """Return a list of {symbol: scan_fields} for an index. The ingest loop
        (Phase 1) already supplies the raw bars; ranking/feature extraction lands in Phase 2."""
        raise NotImplementedError("scanner feature extraction lands in Phase 2")
