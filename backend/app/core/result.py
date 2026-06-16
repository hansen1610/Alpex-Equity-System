"""Result[T] — the anti-hallucination spine (PRD §8, §16).

Every engine and provider returns a ``Result``. The status makes "no data / bad
data / locked" an explicit, typed value rather than a silent ``None``/``float``
that downstream code could misread as a tradeable signal.

Status vocabulary (PRD §8 "Allowed Responses" + §16 risk lock):
    OK                 data is present and usable
    NO_TRADE           explicitly decline to trade (PRD Principle 3)
    WAIT               transient stall / stale data; retry later
    INSUFFICIENT_DATA  required inputs missing (never invent them — PRD §8)
    DATA_CONFLICT      sources disagree and higher tier did not resolve (PRD §7)
    TRADING_LOCK       a risk limit is breached (PRD §16)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Generic, TypeVar

T = TypeVar("T")

# Statuses that mean "absolutely do not open/hold a position from this".
_NON_TRADEABLE = frozenset()


class ResultStatus(str, Enum):
    OK = "OK"
    NO_TRADE = "NO_TRADE"
    WAIT = "WAIT"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"
    DATA_CONFLICT = "DATA_CONFLICT"
    TRADING_LOCK = "TRADING_LOCK"

    @property
    def is_ok(self) -> bool:
        return self is ResultStatus.OK

    @property
    def is_tradeable(self) -> bool:
        """Only ``OK`` is tradeable; every other status blocks a trade."""
        return self is ResultStatus.OK

    @property
    def is_blocker(self) -> bool:
        """Hard blockers that must halt the pipeline, not just defer it."""
        return self in {ResultStatus.INSUFFICIENT_DATA, ResultStatus.DATA_CONFLICT, ResultStatus.TRADING_LOCK}


@dataclass(frozen=True, slots=True)
class Result(Generic[T]):
    """A typed outcome carrying optional payload ``data`` and a human-readable ``reason``."""

    status: ResultStatus
    data: T | None = None
    reason: str = ""
    details: dict[str, object] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.status.is_ok

    @property
    def tradeable(self) -> bool:
        return self.status.is_tradeable

    # ── constructors ───────────────────────────────────────────────
    @classmethod
    def success(cls, data: T, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.OK, data=data, reason=reason, details=dict(details))

    @classmethod
    def no_trade(cls, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.NO_TRADE, reason=reason, details=dict(details))

    @classmethod
    def wait(cls, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.WAIT, reason=reason, details=dict(details))

    @classmethod
    def insufficient(cls, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.INSUFFICIENT_DATA, reason=reason, details=dict(details))

    @classmethod
    def conflict(cls, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.DATA_CONFLICT, reason=reason, details=dict(details))

    @classmethod
    def locked(cls, *, reason: str = "", **details: object) -> Result[T]:
        return cls(ResultStatus.TRADING_LOCK, reason=reason, details=dict(details))

    def __bool__(self) -> bool:  # `if result:` reads as "is this an OK result"
        return self.ok


# Convenience alias used across the data layer.
DataResult = Result
