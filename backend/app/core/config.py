"""Application settings (12-factor, Pydantic Settings v2).

Env vars are unprefixed to match the ``.env.example`` template (e.g. ``DB_URL``).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Repo-root .env, resolved from this file so settings load regardless of CWD
# (e.g. when `alembic` runs from backend/). In Docker, real env vars take
# precedence and a missing file is tolerated.
_REPO_ROOT = Path(__file__).resolve().parents[3]
_ENV_FILE = _REPO_ROOT / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(_ENV_FILE), env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # ── app ──
    app_env: str = "dev"  # dev | paper | prod
    app_log_level: str = "INFO"
    app_secret_key: str = "change-me-in-production"

    # ── database (TimescaleDB) ──
    db_url: str = "postgresql+asyncpg://alpex:alpex@localhost:5435/alpex"
    db_pool_size: int = 10
    db_max_overflow: int = 20
    db_echo: bool = False

    # ── redis ──
    redis_url: str = "redis://localhost:6380/0"

    # ── market data ──
    data_provider: str = "yfinance"  # yfinance | broker | bei
    yf_rate_limit_per_min: int = 120  # raised from 40 — 40 throttled a 10-symbol train
    yf_cache_dir: str = "./data/raw"

    # ── broker API (Phase 6 — Tier-2 verified data + live execution) ──
    broker_base_url: str = ""  # e.g. https://api.your-broker.co.id/v1
    broker_api_key: str = ""
    broker_api_secret: str = ""

    # ── paper trading (Phase 4) ──
    paper_capital: float = 100_000_000.0  # IDR starting capital for paper trading

    # ── decision validators (PRD §15) ──
    liquidity_min_notional: float = 1_000_000_000.0  # IDR avg daily notional floor

    # ── composite signal weights (user-defined: Trend 40 + AI 40 + Fib 20) ──
    signal_weight_trend: float = 40.0
    signal_weight_ai: float = 40.0
    signal_weight_fib: float = 20.0

    # ── risk envelope (PRD §16) ──
    risk_per_trade_pct: float = 0.5
    risk_daily_loss_pct: float = 2.0
    risk_weekly_loss_pct: float = 5.0
    risk_max_drawdown_pct: float = 10.0
    risk_max_exposure_pct: float = 20.0

    # ── trading / consensus (PRD §14) ──
    trading_mode: str = "paper"  # paper | live
    consensus_min_models: int = 3
    consensus_threshold_no_trade: float = 75.0
    consensus_threshold_candidate: float = 85.0

    # ── decision (PRD §15) ──
    # PRD: all validations must pass. While volume/liquidity/breadth/sector engines
    # are pending, strict mode blocks TRADE. Set false for dev/demo to treat pending as pass.
    decision_require_all_validations: bool = True

    # ── scheduling ──
    scanner_interval_seconds: int = 60
    ranking_interval_seconds: int = 60
    scheduler_enabled: bool = False  # ingest loop OFF by default (saturates yfinance in dev)

    # ── gitnexus ──
    gitnexus_autoindex: bool = False

    # ── derived helpers ──
    @property
    def is_dev(self) -> bool:
        return self.app_env == "dev"

    @property
    def is_paper(self) -> bool:
        return self.trading_mode == "paper"

    @property
    def is_live(self) -> bool:
        return self.trading_mode == "live"

    def model_post_init(self, __context: object) -> None:
        # dev convenience: echo SQL unless explicitly set
        if self.is_dev and "db_echo" not in self.model_fields_set:
            object.__setattr__(self, "db_echo", True)


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()


# Module-level shortcut for engines that need config at import-graph time only.
settings = get_settings
