"""Value objects for money and ratios.

Money/percent never use bare ``float`` (PRD: no float bugs in risk math). All
monetary DB columns are ``NUMERIC(19,4)``; these objects wrap :class:`Decimal`.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

_TWO_PLACES = Decimal("0.01")
_FOUR_PLACES = Decimal("0.0001")


def _to_decimal(v: Decimal | int | float | str) -> Decimal:
    if isinstance(v, Decimal):
        return v
    if isinstance(v, float):
        # Go through str to avoid float binary artefacts.
        return Decimal(str(v))
    return Decimal(v)


@dataclass(frozen=True, slots=True)
class Money:
    """An amount of currency (IDR by default for IDX). Decimal-backed."""

    amount: Decimal
    currency: str = "IDR"

    def __post_init__(self) -> None:
        object.__setattr__(self, "amount", _to_decimal(self.amount).quantize(_FOUR_PLACES, rounding=ROUND_HALF_UP))

    @classmethod
    def of(cls, amount: Decimal | int | float | str, currency: str = "IDR") -> Money:
        return cls(_to_decimal(amount), currency)

    def __add__(self, other: Money) -> Money:
        self._check(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: Money) -> Money:
        self._check(other)
        return Money(self.amount - other.amount, self.currency)

    def __mul__(self, factor: Decimal | int | float) -> Money:
        return Money(self.amount * _to_decimal(factor), self.currency)

    __rmul__ = __mul__

    def is_positive(self) -> bool:
        return self.amount > 0

    def _check(self, other: Money) -> None:
        if other.currency != self.currency:
            raise ValueError(f"currency mismatch: {self.currency} vs {other.currency}")

    def __str__(self) -> str:
        return f"{self.amount.quantize(_TWO_PLACES)} {self.currency}"


@dataclass(frozen=True, slots=True)
class Percent:
    """A percentage in percent units (e.g. ``Percent(2.0)`` == 2%)."""

    value: Decimal  # in percent, e.g. 2.0 means 2%

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", _to_decimal(self.value))

    @classmethod
    def of(cls, value: Decimal | int | float | str) -> Percent:
        return cls(_to_decimal(value))

    def as_fraction(self) -> Decimal:
        """2% -> 0.02."""
        return self.value / Decimal(100)

    def __mul__(self, factor: Decimal | int | float) -> Percent:
        return Percent(self.value * _to_decimal(factor))

    def __str__(self) -> str:
        return f"{self.value}%"


@dataclass(frozen=True, slots=True)
class Bps:
    """Basis points (1 bp = 0.01%)."""

    value: Decimal

    def __post_init__(self) -> None:
        object.__setattr__(self, "value", _to_decimal(self.value))

    @classmethod
    def of(cls, value: Decimal | int | float | str) -> Bps:
        return cls(_to_decimal(value))

    def as_fraction(self) -> Decimal:
        return self.value / Decimal(10000)

    def __str__(self) -> str:
        return f"{self.value}bp"
