"""Runtime-customizable settings overrides (PRD §16/§14/§15/§17/§20).

Env vars (``.env``) provide the base defaults via ``get_settings()``. This layer lets
users override the **safe set** at runtime (no restart): the customizable fields are
read by engines/engines-constructors that are freshly built per request, so an override
applies on the next request. The provider singleton (``yf_rate_limit``) and scheduler
are NOT overridden here (restart-bound). Stored in the ``app_setting`` table, mirrored
in-process for cheap reads.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings


# key -> (label, group, python type, min, max)
@dataclass(frozen=True, slots=True)
class Field:
    key: str
    label: str
    group: str
    type: str  # "number" | "int" | "bool"
    min: float | None = None
    max: float | None = None


CUSTOMIZABLE: list[Field] = [
    Field("risk_per_trade_pct", "Risk per Trade", "Risk", "number", 0.0, 5.0),
    Field("risk_daily_loss_pct", "Max Daily Loss", "Risk", "number", 0.0, 20.0),
    Field("risk_weekly_loss_pct", "Max Weekly Loss", "Risk", "number", 0.0, 50.0),
    Field("risk_max_drawdown_pct", "Max Drawdown", "Risk", "number", 0.0, 50.0),
    Field("risk_max_exposure_pct", "Max Exposure", "Risk", "number", 0.0, 100.0),
    Field("consensus_min_models", "Min Models (consensus)", "Consensus", "int", 1, 10),
    Field("consensus_threshold_no_trade", "No-Trade Threshold", "Consensus", "number", 0.0, 100.0),
    Field("consensus_threshold_candidate", "Candidate Threshold", "Consensus", "number", 0.0, 100.0),
    Field("decision_require_all_validations", "Require All Validations", "Decision", "bool"),
    Field("paper_capital", "Paper Capital (IDR)", "Capital & Liquidity", "number", 1.0),
    Field("liquidity_min_notional", "Liquidity Floor (IDR)", "Capital & Liquidity", "number", 0.0),
    Field("signal_weight_trend", "Trend Weight %", "Signal Weights", "number", 0.0, 100.0),
    Field("signal_weight_ai", "AI Forecast Weight %", "Signal Weights", "number", 0.0, 100.0),
    Field("signal_weight_fib", "Fibonacci Weight %", "Signal Weights", "number", 0.0, 100.0),
]

_BY_KEY: dict[str, Field] = {f.key: f for f in CUSTOMIZABLE}

# in-memory mirror of the app_setting table (loaded at startup / refreshed on PUT)
_overrides: dict[str, str] = {}


def get_overrides() -> dict[str, str]:
    return dict(_overrides)


async def load_overrides_from_db(session: AsyncSession) -> None:
    """Load all overrides into the in-memory mirror (call at startup + after PUT)."""
    from app.db.models.app_setting import AppSetting  # local import keeps the import graph light

    global _overrides
    result = await session.execute(select(AppSetting.key, AppSetting.value))
    _overrides = {row[0]: row[1] for row in result.all()}


def _coerce(field: Field, raw: str) -> Any:
    if field.type == "bool":
        if raw.lower() in {"true", "1", "yes", "on"}:
            return True
        if raw.lower() in {"false", "0", "no", "off"}:
            return False
        raise ValueError(f"{field.key}: expected true/false, got {raw!r}")
    val = int(raw) if field.type == "int" else float(raw)
    if field.min is not None and val < field.min:
        raise ValueError(f"{field.key}: {val} below minimum {field.min}")
    if field.max is not None and val > field.max:
        raise ValueError(f"{field.key}: {val} above maximum {field.max}")
    return val


def _parse_all() -> dict[str, Any]:
    """Parse the in-memory overrides into typed values for model_copy(update=…)."""
    parsed: dict[str, Any] = {}
    for key, raw in _overrides.items():
        field = _BY_KEY.get(key)
        if field is None:
            continue
        parsed[key] = _coerce(field, raw)
    return parsed


def get_effective_settings() -> Settings:
    """Base env settings with runtime overrides applied (cheap model_copy)."""
    base = get_settings()
    parsed = _parse_all()
    if not parsed:
        return base
    return base.model_copy(update=parsed)


async def apply_overrides(session: AsyncSession, items: dict[str, Any]) -> dict[str, Any]:
    """Validate + persist a batch of overrides, refresh the in-memory mirror.

    ``items`` = {key: value}. Raises ``ValueError`` on any invalid key/value
    (caller maps to HTTP 422). Returns the parsed values that were applied.
    """
    from app.db.models.app_setting import AppSetting

    # validate all before writing (atomic: nothing persists if one is bad)
    parsed: dict[str, Any] = {}
    for key, value in items.items():
        field = _BY_KEY.get(key)
        if field is None:
            raise ValueError(f"unknown setting: {key}")
        raw = str(value)
        parsed[key] = _coerce(field, raw)

    rows = [
        {"key": key, "value": str(value)}
        for key, value in items.items()
    ]
    if rows:
        stmt = pg_insert(AppSetting).values(rows)
        stmt = stmt.on_conflict_do_update(
            index_elements=["key"],
            set_={"value": stmt.excluded.value, "updated_at": sa_text_now()},
        )
        await session.execute(stmt)

    # refresh mirror
    _overrides.update({key: str(value) for key, value in items.items()})
    return parsed


def sa_text_now():
    """Avoid importing sqlalchemy.text at module top just for one call site."""
    from sqlalchemy import text

    return text("now()")
