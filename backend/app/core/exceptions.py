"""Domain exception hierarchy.

These are raised only for *unexpected* infrastructure failures. Expected
"no/bad data" outcomes travel as :class:`app.core.result.Result` statuses, not
exceptions (PRD §8 anti-hallucination: never invent data, surface it explicitly).
"""

from __future__ import annotations


class AlpexError(Exception):
    """Base class for all Alpex domain errors."""


class ConfigurationError(AlpexError):
    """Settings/env are missing or invalid."""


# ── data edge ────────────────────────────────────────────────────────
class DataProviderError(AlpexError):
    """A provider failed unexpectedly (transport, auth, parsing)."""


class StaleDataError(DataProviderError):
    """Data exists but is older than the configured freshness window."""


# ── risk ─────────────────────────────────────────────────────────────
class RiskLimitBreached(AlpexError):
    """A hard risk limit was hit — should result in a TRADING_LOCK Result."""

    def __init__(self, limit: str, value: float, threshold: float) -> None:
        self.limit = limit
        self.value = value
        self.threshold = threshold
        super().__init__(
            f"Risk limit breached: {limit}={value:.4f} exceeds threshold {threshold:.4f}"
        )


# ── ML ───────────────────────────────────────────────────────────────
class MissingModelWeights(AlpexError):
    """A prediction model was requested but its trained weights are unavailable."""
