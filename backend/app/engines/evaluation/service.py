"""Daily self-evaluation (PRD §22). Win rate, profit factor, Sharpe, Sortino, drawdown."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.result import Result
from app.engines._engine_base import StubEngine

# PRD §22 metrics + §26 success criteria.
EVALUATION_METRICS = (
    "win_rate", "profit_factor", "sharpe_ratio", "sortino_ratio",
    "average_rr", "max_drawdown", "expectancy",
)

# PRD §26 success targets.
SUCCESS_TARGETS = {"profit_factor": 1.8, "sharpe_ratio": 1.5, "max_drawdown": 0.10}


@dataclass(frozen=True, slots=True)
class DailyEvaluation:
    date: str
    metrics: dict[str, float]


class EvaluationEngine(StubEngine):
    name = "evaluation"

    async def evaluate(self, trades: list[dict]) -> Result[DailyEvaluation]:
        """Compute post-market performance metrics. Phase 4+."""
        raise NotImplementedError("daily evaluation lands in Phase 4")
