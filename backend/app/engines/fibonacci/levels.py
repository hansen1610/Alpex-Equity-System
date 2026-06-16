"""Fibonacci levels (PRD §12A). Real constants + level math; pure functions."""

from __future__ import annotations

from decimal import Decimal

# PRD §12A retracement ratios.
RETRACEMENTS: tuple[Decimal, ...] = (
    Decimal("0.236"), Decimal("0.382"), Decimal("0.500"), Decimal("0.618"), Decimal("0.786"),
)
# PRD §12A extension ratios.
EXTENSIONS: tuple[Decimal, ...] = (
    Decimal("1.272"), Decimal("1.618"), Decimal("2.618"), Decimal("4.236"),
)
# PRD §12A take-profit targets.
TP_TARGETS: tuple[Decimal, ...] = (Decimal("1.272"), Decimal("1.618"), Decimal("2.618"))


def retracement_price(swing_high: Decimal, swing_low: Decimal, ratio: Decimal) -> Decimal:
    """Price at a retracement ``ratio`` of the swing (0..1 between low and high)."""
    return swing_high - (swing_high - swing_low) * ratio


def extension_price(swing_high: Decimal, swing_low: Decimal, ratio: Decimal) -> Decimal:
    """Price at an extension ``ratio`` beyond the swing (projection from swing_low)."""
    return swing_low + (swing_high - swing_low) * ratio
