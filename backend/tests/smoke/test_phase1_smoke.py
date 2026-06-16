"""Phase 1 smoke test (PRD §26): yfinance -> TimescaleDB -> FastAPI end-to-end.

Requires the Docker stack up and migrations applied (the ``db_ready``/``seeded``
fixtures handle migration + seeding; they skip if the DB is unreachable).
The yfinance calls need network and skip gracefully when the upstream is down.
"""

from __future__ import annotations

import pytest

pytestmark = pytest.mark.asyncio


def _bars_to_rows(instrument_id: int, bars: list) -> list[dict]:
    return [
        {
            "instrument_id": instrument_id,
            "ts": b.ts,
            "granularity": b.granularity.value,
            "open": b.open,
            "high": b.high,
            "low": b.low,
            "close": b.close,
            "volume": b.volume,
            "value": b.value,
            "source": b.source,
            "data_tier": b.data_tier.value,
        }
        for b in bars
    ]


async def test_provider_history_bbc(seeded):
    from app.providers.yfinance_provider import YFinanceProvider

    res = await YFinanceProvider().get_history("BBCA", period="1mo")
    if not res.ok:
        pytest.skip(f"yfinance unavailable: {res.reason}")
    assert len(res.data) >= 10
    assert all(b.data_tier.value == 3 for b in res.data)  # Tier 3 (PRD §6)
    assert all(b.symbol == "BBCA" for b in res.data)


async def test_upsert_and_count(seeded, db_session):
    from app.db.repositories import instrument_repo, ohlcv_repo
    from app.providers.yfinance_provider import YFinanceProvider

    res = await YFinanceProvider().get_history("BBCA", period="1mo")
    if not res.ok:
        pytest.skip(f"yfinance unavailable: {res.reason}")
    inst = await instrument_repo.get_instrument(db_session, "BBCA")
    await ohlcv_repo.upsert_bars(db_session, _bars_to_rows(inst.id, res.data))
    await db_session.commit()
    n = await ohlcv_repo.count_bars(db_session, inst.id)
    assert n == len(res.data)


async def test_api_history(client):
    r = await client.get("/api/v1/marketdata/BBCA/history", params={"period": "1mo"})
    if r.status_code == 503:
        pytest.skip("yfinance unavailable via API")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list) and len(data) >= 1


async def test_universe(seeded, client):
    r = await client.get("/api/v1/marketdata/universe", params={"index": "LQ45"})
    assert r.status_code == 200
    symbols = [x["symbol"] for x in r.json()]
    assert "BBCA" in symbols


async def test_health_ready(client, db_ready):
    r = await client.get("/api/v1/health/ready")
    assert r.status_code == 200
    assert r.json()["checks"]["db"] == "ok"


async def test_insufficient_data_path():
    """Anti-hallucination edge: a bogus symbol surfaces INSUFFICIENT_DATA/WAIT, never OK."""
    from app.providers.yfinance_provider import YFinanceProvider

    res = await YFinanceProvider().get_history("ZZZZNOTATICKER", period="1mo")
    assert not res.ok
    assert res.status.value in {"INSUFFICIENT_DATA", "WAIT", "DATA_CONFLICT"}
