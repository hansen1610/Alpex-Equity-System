"""Daily self-evaluation engine (PRD §22). Wraps the pure metrics in ``metrics.py``."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.engines.evaluation.metrics import Trade, evaluate

# PRD §22 metrics + §26 success criteria.
EVALUATION_METRICS = (
    "win_rate", "profit_factor", "sharpe_ratio", "sortino_ratio",
    "average_rr", "max_drawdown", "expectancy",
)

# PRD §26 success targets.
SUCCESS_TARGETS = {"profit_factor": 1.8, "sharpe_ratio": 1.5, "max_drawdown": 0.10}


class EvaluationEngine(StubEngine):
    name = "evaluation"

    async def evaluate(self, trades: list[Trade]) -> Result[dict]:
        """Compute post-market performance metrics. Empty trade list -> INSUFFICIENT_DATA."""
        if not trades:
            return Result.insufficient(reason="no trades to evaluate")
        metrics = evaluate(trades)
        metrics["meets_targets"] = all(
            self._meets(k, metrics[k]) for k in SUCCESS_TARGETS
        )
        return Result.success(metrics, n_trades=len(trades))

    @staticmethod
    def _meets(key: str, value: float) -> bool:
        target = SUCCESS_TARGETS[key]
        if key == "max_drawdown":
            return value < target  # lower is better
        return value > target  # higher is better

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail=f"metrics={list(EVALUATION_METRICS)}")
