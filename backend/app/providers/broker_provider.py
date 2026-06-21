"""BrokerProvider — Tier-2 market data from an Indonesian broker API (PRD §6).

Tier-2 (market feed, verified) — when wired, decisions can reach CANDIDATE grade
(not capped at WATCHLIST like Tier-3 yfinance). This is a SCAFFOLD: fill in the
actual HTTP calls when you have broker API credentials (see docs/broker-integration.md).

Anti-hallucination: without credentials/API, all methods return INSUFFICIENT_DATA.
"""

from __future__ import annotations

from datetime import datetime

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.result import Result
from app.providers.base import HealthStatus
from app.schemas.marketdata import (
    DataTier,
    InstrumentMeta,
    InstrumentRef,
    Interval,
    OHLCVBar,
    Quote,
    Universe,
)

_log = get_logger(__name__)


class BrokerProvider:
    """Concrete Tier-2 provider for an Indonesian securities broker API.

    Implements the MarketDataProvider protocol. data_tier=TIER2_MARKET (verified),
    so consensus can reach CANDIDATE and drive auto-execution (PRD §14/§15).
    """

    name = "broker"
    data_tier = DataTier.TIER2_MARKET

    def __init__(self) -> None:
        s = get_settings()
        self._base_url = s.broker_base_url
        self._api_key = s.broker_api_key
        self._api_secret = s.broker_api_secret
        self._timeout = 15.0

    @property
    def _has_credentials(self) -> bool:
        return bool(self._api_key and self._api_secret and self._base_url)

    @property
    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}", "X-API-Secret": self._api_secret}

    # ── universe ────────────────────────────────────────────────────
    async def list_universe(self, index: Universe) -> Result[list[InstrumentRef]]:
        # TODO: GET {base_url}/universe/{index} → parse constituents
        return Result.insufficient(
            reason="broker universe endpoint not configured; seed via data/seed/*.csv",
            index=index.value,
        )

    # ── history ─────────────────────────────────────────────────────
    async def get_history(
        self,
        symbol: str,
        *,
        interval: Interval = Interval.D1,
        period: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> Result[list[OHLCVBar]]:
        if not self._has_credentials:
            return Result.insufficient(
                reason="broker API not configured (set BROKER_API_KEY/BROKER_API_SECRET/BROKER_BASE_URL)",
                symbol=symbol,
            )
        # TODO: GET {base_url}/history?symbol={symbol}&interval={interval}&period={period}
        # → parse OHLCV rows → OHLCVBar list with data_tier=TIER2_MARKET
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.get(
                    f"{self._base_url}/history",
                    headers=self._headers,
                    params={"symbol": symbol, "interval": interval.value, "period": period or "1mo"},
                )
                resp.raise_for_status()
                data = resp.json()
                # TODO: adapt this parse to the broker's response schema
                bars = [
                    OHLCVBar(
                        ts=datetime.fromisoformat(row["ts"]),
                        symbol=symbol,
                        open=__import__("decimal").Decimal(str(row["open"])),
                        high=__import__("decimal").Decimal(str(row["high"])),
                        low=__import__("decimal").Decimal(str(row["low"])),
                        close=__import__("decimal").Decimal(str(row["close"])),
                        volume=int(row.get("volume", 0)),
                        granularity=interval,
                        source=self.name,
                        data_tier=self.data_tier,
                    )
                    for row in data.get("bars", [])
                ]
                if not bars:
                    return Result.insufficient(reason="no bars returned", symbol=symbol)
                return Result.success(bars, symbol=symbol, tier="market")
        except Exception as exc:
            _log.warning("broker.history_error", symbol=symbol, error=str(exc))
            return Result.wait(reason=f"broker request failed: {exc}", symbol=symbol)

    # ── quote ───────────────────────────────────────────────────────
    async def get_quote(self, symbol: str) -> Result[Quote]:
        if not self._has_credentials:
            return Result.insufficient(reason="broker API not configured", symbol=symbol)
        # TODO: GET {base_url}/quote?symbol={symbol}
        try:
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                resp = await client.get(f"{self._base_url}/quote", headers=self._headers, params={"symbol": symbol})
                resp.raise_for_status()
                d = resp.json()
                from decimal import Decimal

                return Result.success(
                    Quote(
                        symbol=symbol,
                        price=Decimal(str(d["price"])),
                        ts=datetime.fromisoformat(d.get("ts", datetime.utcnow().isoformat())),
                        volume=int(d.get("volume", 0)) or None,
                        source=self.name,
                        data_tier=self.data_tier,
                    ),
                    symbol=symbol,
                )
        except Exception as exc:
            return Result.wait(reason=f"quote request failed: {exc}", symbol=symbol)

    # ── metadata ────────────────────────────────────────────────────
    async def get_metadata(self, symbol: str) -> Result[InstrumentMeta]:
        return Result.insufficient(reason="broker metadata endpoint not configured", symbol=symbol)

    # ── health ──────────────────────────────────────────────────────
    async def healthcheck(self) -> HealthStatus:
        if not self._has_credentials:
            return HealthStatus(healthy=False, detail="no credentials configured")
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(f"{self._base_url}/health", headers=self._headers)
                return HealthStatus(healthy=resp.status_code == 200, detail=f"HTTP {resp.status_code}")
        except Exception as exc:
            return HealthStatus(healthy=False, detail=str(exc))
