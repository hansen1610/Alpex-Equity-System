"""Fibonacci learning engine (PRD §12B).

Evaluates historical performance of Fibonacci setups: per-level win rate, average
return, best/worst level. Pure aggregation — feeds weekly reports & parameter tuning.
"""

from __future__ import annotations

from collections import defaultdict

from app.core.result import Result
from app.engines._engine_base import EngineHealth, StubEngine
from app.schemas.fibonacci import FibLearningReport


def aggregate(outcomes: list[dict]) -> dict[str, dict]:
    """``[{level: "0.500", return: 0.03}, ...]`` -> per-level stats."""
    by_level: dict[str, list[float]] = defaultdict(list)
    for o in outcomes:
        by_level[str(o["level"])].append(float(o["return"]))
    report: dict[str, dict] = {}
    for lvl, rets in by_level.items():
        wins = sum(1 for r in rets if r > 0)
        report[lvl] = {
            "n": len(rets),
            "win_rate": round(100.0 * wins / len(rets), 2),
            "avg_return": round(sum(rets) / len(rets), 5),
        }
    return report


class FibLearningEngine(StubEngine):
    name = "fibonacci_learning"

    async def evaluate(self, outcomes: list[dict]) -> Result[FibLearningReport]:
        """Aggregate Fibonacci setup outcomes into a learning report (PRD §12B)."""
        if not outcomes:
            return Result.insufficient(reason="no fib setup outcomes to evaluate")
        by_level = aggregate(outcomes)
        best = max(by_level, key=lambda lvl: by_level[lvl]["win_rate"])
        worst = min(by_level, key=lambda lvl: by_level[lvl]["win_rate"])
        return Result.success(
            FibLearningReport(by_level=by_level, total_setups=len(outcomes), best_level=best, worst_level=worst),
            levels=len(by_level),
        )

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail="per-level win-rate / avg-return aggregation")
