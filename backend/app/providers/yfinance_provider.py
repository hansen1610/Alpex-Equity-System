"""YFinanceProvider — Yahoo Finance via the ``yfinance`` library (PRD Tier 3).

Tier-3 ("unverified, research-grade"). The sync ``yfinance`` calls run in a worker
thread (``asyncio.to_thread``) so they never block the event loop. All outcomes are
``Result``-typed: missing/empty data → ``INSUFFICIENT_DATA``, throttling/network →
``WAIT``. Nothing is ever fabricated.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from decimal import Decimal

from app.core import redis as redis_client
from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.result import Result
from app.providers.base import HealthStatus
from app.providers.governance import tier_name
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

# Platform Interval -> yfinance interval string.
_YF_INTERVAL = {
    Interval.M1: "1m",
    Interval.M5: "5m",
    Interval.M15: "15m",
    Interval.H1: "60m",
    Interval.D1: "1d",
}


def _dec(v: object) -> Decimal:
    """Numeric -> Decimal without float artefacts."""
    return Decimal(str(v)) if v is not None and v == v else Decimal("0")  # NaN guard


def _ensure_jk(symbol: str) -> str:
    """IDX tickers trade on Yahoo with the ``.JK`` suffix."""
    return symbol if symbol.upper().endswith(".JK") else f"{symbol}.JK"


class YFinanceProvider:
    """Concrete Tier-3 provider. Implements the MarketDataProvider protocol structurally."""

    name = "yfinance"
    data_tier = DataTier.TIER3_RESEARCH

    def __init__(self, rate_limit_per_min: int | None = None) -> None:
        s = get_settings()
        self._rate_limit = rate_limit_per_min or s.yf_rate_limit_per_min

    # ── rate limiting ───────────────────────────────────────────────
    async def _allow(self) -> bool:
        key = f"rl:yfinance:{datetime.now(UTC).strftime('%Y%m%d%H%M')}"
        return await redis_client.rate_limit_allow(key, self._rate_limit, window_seconds=60)

    # ── universe ────────────────────────────────────────────────────
    async def list_universe(self, index: Universe) -> Result[list[InstrumentRef]]:
        # yfinance cannot enumerate index constituents — be explicit, don't invent.
        return Result.insufficient(
            reason=f"yfinance does not expose {index.value} constituents; "
            "seed via data/seed/*.csv and the instrument table",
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
        if not await self._allow():
            return Result.wait(reason="yfinance rate limit reached", symbol=symbol)

        yf_interval = _YF_INTERVAL.get(interval, "1d")
        tk = _ensure_jk(symbol)
        kwargs: dict[str, object] = {"interval": yf_interval, "auto_adjust": False, "progress": False}
        if start is not None or end is not None:
            kwargs["start"] = (start or datetime(2000, 1, 1)).strftime("%Y-%m-%d")
            if end is not None:
                kwargs["end"] = end.strftime("%Y-%m-%d")
        else:
            kwargs["period"] = period or "1mo"

        try:
            df = await asyncio.to_thread(self._download, tk, kwargs)
        except Exception as exc:
            _log.warning("yfinance.history_error", symbol=symbol, error=str(exc))
            return Result.wait(reason=f"yfinance request failed: {exc}", symbol=symbol)

        if df is None or getattr(df, "empty", True):
            return Result.insufficient(reason="no bars returned", symbol=symbol, interval=interval.value)

        bars = self._df_to_bars(df, symbol, interval)
        if not bars:
            return Result.insufficient(reason="parsed zero bars", symbol=symbol)
        _log.info("yfinance.history_ok", symbol=symbol, bars=len(bars))
        return Result.success(bars, symbol=symbol, tier=tier_name(self.data_tier))

    @staticmethod
    def _download(ticker: str, kwargs: dict[str, object]):
        import yfinance as yf  # imported lazily inside the worker thread

        return yf.download(ticker, **kwargs)  # type: ignore[arg-type]

    def _df_to_bars(self, df, symbol: str, interval: Interval) -> list[OHLCVBar]:
        bars: list[OHLCVBar] = []
        # Flatten a possible MultiIndex on columns (single-ticker download).
        cols = df.columns.get_level_values(0) if hasattr(df.columns, "get_level_values") else df.columns
        for ts, row in zip(df.index, df.itertuples(index=False), strict=False):
            d = dict(zip(cols, row, strict=False))
            try:
                bars.append(
                    OHLCVBar(
                        ts=ts.to_pydatetime() if hasattr(ts, "to_pydatetime") else ts,
                        symbol=symbol,
                        open=_dec(d.get("Open")),
                        high=_dec(d.get("High")),
                        low=_dec(d.get("Low")),
                        close=_dec(d.get("Close")),
                        volume=int(d.get("Volume") or 0),
                        granularity=interval,
                        source=self.name,
                        data_tier=self.data_tier,
                    )
                )
            except (TypeError, ValueError) as exc:
                _log.warning("yfinance.bar_skip", symbol=symbol, error=str(exc))
        return bars

    # ── quote ───────────────────────────────────────────────────────
    async def get_quote(self, symbol: str) -> Result[Quote]:
        if not await self._allow():
            return Result.wait(reason="yfinance rate limit reached", symbol=symbol)
        tk = _ensure_jk(symbol)
        try:
            info = await asyncio.to_thread(self._fast_info, tk)
        except Exception as exc:
            return Result.wait(reason=f"quote request failed: {exc}", symbol=symbol)
        price = info.get("last_price")
        if price is None:
            return Result.insufficient(reason="no last price", symbol=symbol)
        return Result.success(
            Quote(
                symbol=symbol,
                price=_dec(price),
                ts=datetime.now(UTC),
                day_open=_dec(info.get("open")) if info.get("open") else None,
                day_high=_dec(info.get("day_high")) if info.get("day_high") else None,
                day_low=_dec(info.get("day_low")) if info.get("day_low") else None,
                prev_close=_dec(info.get("previous_close")) if info.get("previous_close") else None,
                volume=int(info.get("last_volume") or 0) or None,
                source=self.name,
                data_tier=self.data_tier,
            ),
            symbol=symbol,
        )

    @staticmethod
    def _fast_info(ticker: str) -> dict[str, object]:
        import yfinance as yf

        fi = yf.Ticker(ticker).fast_info
        keys = ["last_price", "previous_close", "open", "day_high", "day_low", "last_volume"]
        return {k: getattr(fi, k, None) for k in keys}

    # ── metadata ────────────────────────────────────────────────────
    async def get_metadata(self, symbol: str) -> Result[InstrumentMeta]:
        tk = _ensure_jk(symbol)
        try:
            info = await asyncio.to_thread(self._ticker_info, tk)
        except Exception as exc:
            return Result.insufficient(reason=f"metadata request failed: {exc}", symbol=symbol)
        name = info.get("longName") or info.get("shortName")
        if not name:
            return Result.insufficient(reason="no instrument name resolved", symbol=symbol)
        return Result.success(
            InstrumentMeta(
                symbol=symbol,
                name=name,
                sector=info.get("sector"),
                listing_tier=info.get("quoteType"),
            ),
            symbol=symbol,
        )

    @staticmethod
    def _ticker_info(ticker: str) -> dict[str, object]:
        import yfinance as yf

        info = yf.Ticker(ticker).info or {}
        return {k: info.get(k) for k in ("longName", "shortName", "sector", "quoteType")}

    # ── health ──────────────────────────────────────────────────────
    async def healthcheck(self) -> HealthStatus:
        res = await self.get_quote("BBCA.JK")
        return HealthStatus(healthy=res.ok, detail=res.reason)
