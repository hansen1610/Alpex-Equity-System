"""Label encoding for the prediction models (PRD §13)."""

from __future__ import annotations

# Integer class codes used by the classifiers.
HOLD = 0
BUY = 1
SELL = 2

CODE_TO_DIRECTION: dict[int, str] = {HOLD: "HOLD", BUY: "BUY", SELL: "SELL"}
DIRECTION_TO_CODE: dict[str, int] = {v: k for k, v in CODE_TO_DIRECTION.items()}


def label_forward_return(fwd_return: float, *, threshold: float = 0.0) -> int:
    """Map a forward return to a class code."""
    if fwd_return > threshold:
        return BUY
    if fwd_return < -threshold:
        return SELL
    return HOLD
