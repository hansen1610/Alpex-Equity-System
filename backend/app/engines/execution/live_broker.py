"""LiveBroker — real order placement via a broker API (PRD §18, Phase 6).

Scaffold: implements the Broker protocol (place_order, cancel_order, get_position)
for LIVE trading. Fill in the actual API calls with your broker credentials.
Only enabled when TRADING_MODE=live AND broker credentials are set.
"""

from __future__ import annotations

import uuid

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.engines.execution.base import OrderRequest, OrderResult

_log = get_logger(__name__)


class LiveBroker:
    """Real broker order placement. NOT paper — use PaperBroker for simulation."""

    name = "live"

    def __init__(self) -> None:
        s = get_settings()
        self._base_url = s.broker_base_url
        self._api_key = s.broker_api_key
        self._api_secret = s.broker_api_secret

    async def place_order(self, request: OrderRequest) -> OrderResult:
        oid = uuid.uuid4().hex[:12]
        if not self._has_credentials:
            return OrderResult(order_id=oid, status="REJECTED", filled_price=None, detail="broker not configured")

        try:
            async with httpx.AsyncClient(timeout=15) as client:
                resp = await client.post(
                    f"{self._base_url}/orders",
                    headers={"Authorization": f"Bearer {self._api_key}", "X-API-Secret": self._api_secret},
                    json={
                        "symbol": request.symbol,
                        "side": request.side.value,
                        "qty": str(request.qty),
                        "type": request.order_type.value,
                        "limit_price": str(request.limit_price) if request.limit_price else None,
                    },
                )
                resp.raise_for_status()
                d = resp.json()
                return OrderResult(
                    order_id=d.get("order_id", oid),
                    status=d.get("status", "PENDING"),
                    filled_price=request.limit_price,
                    detail=d.get("detail", ""),
                )
        except Exception as exc:
            _log.warning("live.order_failed", order_id=oid, error=str(exc))
            return OrderResult(order_id=oid, status="REJECTED", filled_price=None, detail=str(exc))

    async def cancel_order(self, order_id: str) -> bool:
        if not self._has_credentials:
            return False
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.delete(
                    f"{self._base_url}/orders/{order_id}",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                )
                return resp.status_code in {200, 204}
        except Exception:
            return False

    async def get_position(self, symbol: str):
        from decimal import Decimal

        if not self._has_credentials:
            return Decimal("0")
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(
                    f"{self._base_url}/positions/{symbol}",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                )
                resp.raise_for_status()
                return Decimal(str(resp.json().get("qty", 0)))
        except Exception:
            return Decimal("0")

    @property
    def _has_credentials(self) -> bool:
        return bool(self._api_key and self._api_secret and self._base_url)
