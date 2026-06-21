# Broker Integration Guide (Phase 6 — Tier-2 Verified Data + Live Execution)

## Why
yfinance is **Tier-3** (unverified) — signals cap at WATCHLIST, never CANDIDATE, so the
decision engine can never emit TRADE. A **broker API** provides **Tier-2** (verified market
feed): signals can reach CANDIDATE → auto-execution unlocks. This is the path to live trading
(after the 60-day paper validation gate, PRD §26).

## What's scaffolded
- `app/providers/broker_provider.py` — `BrokerProvider` implements `MarketDataProvider` with
  `data_tier = TIER2_MARKET`. Methods (`get_history`, `get_quote`, `list_universe`) are HTTP
  stubs: they call `{BROKER_BASE_URL}/history`, `/quote`, `/universe` and parse a generic JSON
  schema. Fill in your broker's actual endpoints + auth + response schema.
- `app/engines/execution/live_broker.py` — `LiveBroker` implements the `Broker` protocol
  (`place_order`, `cancel_order`, `get_position`) for real order placement.
- Config: `BROKER_BASE_URL`, `BROKER_API_KEY`, `BROKER_API_SECRET` in `.env`.
- Registry: `DATA_PROVIDER=broker` switches from yfinance to BrokerProvider.

## How to integrate

### 1. Choose a broker
Indonesian securities brokers with API access (verify availability + docs):
| Broker | API | Notes |
|---|---|---|
| Sinarmas Sekuritas | REST | RDN-based; check for developer API |
| BNI Sekuritas | REST | Institutional focus |
| Indopremiere (IPOT) | REST/WS | Retail; check API access |
| Mirae Asset | REST | Check developer program |
| Stockbit (Bibit/Stockbit Sekuritas) | REST | Modern API; verify broker license |

### 2. Configure
```bash
# .env
DATA_PROVIDER=broker
BROKER_BASE_URL=https://api.your-broker.co.id/v1
BROKER_API_KEY=your_key
BROKER_API_SECRET=your_secret
TRADING_MODE=live   # AFTER 60-day paper validation (PRD §26)
```

### 3. Adapt the provider
Edit `app/providers/broker_provider.py`:
- **Auth**: adjust `_headers` (Bearer token, HMAC, session cookie — per broker spec).
- **`get_history`**: adapt the URL + params + response JSON parse (lines marked `# TODO`).
- **`get_quote`**: adapt to the broker's real-time endpoint.
- **`list_universe`**: broker may expose index constituents directly.

Edit `app/engines/execution/live_broker.py`:
- **`place_order`**: adapt to broker's order API (buy/sell, limit/market, lot size).
- **`cancel_order`**, **`get_position`**: broker's cancel + position endpoints.

### 4. Test
- Set `DATA_PROVIDER=broker` + credentials → `GET /health/ready` → broker healthcheck.
- `GET /marketdata/BBCA/history` → Tier-2 bars (not Tier-3).
- `GET /decision/BBCA` → consensus can now reach CANDIDATE → `action=TRADE`.
- `POST /execute/BBCA` → `LiveBroker.place_order` → real order.

### 5. Go live (after paper validation)
- Set `TRADING_MODE=live`.
- The `execution_pipeline` uses `PaperBroker` for paper and `LiveBroker` for live
  (switch in `engines/execution/service.py` based on `settings.is_live`).

## Architecture notes
- `BrokerProvider` is structurally typed (Protocol) — no engine code changes needed.
- Tier-2 governance: `max_decision_grade(TIER2_MARKET) = "CANDIDATE"` → no cap.
- Anti-hallucination: without credentials, all methods return `INSUFFICIENT_DATA` — the
  system never crashes or fabricates data.
