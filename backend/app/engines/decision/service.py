"""Trade decision engine (PRD §15). ALL validations must pass before entry."""

from __future__ import annotations

from app.core.result import Result
from app.engines._engine_base import StubEngine

# PRD §15 — required validations (every check must pass).
REQUIRED_VALIDATIONS = (
    "trend",
    "volume",
    "liquidity",
    "market_breadth",
    "sector",
    "risk",
    "ai",
)


class DecisionEngine(StubEngine):
    name = "decision"

    async def decide(self, candidate: object) -> Result[object]:
        """Run all validations; emit a TRADE / NO_TRADE decision.

        This is the orchestrator-adjacent engine: it may call risk, consensus, and
        sizing *through their contracts* (never importing their concrete services directly
        beyond construction) and short-circuits to NO_TRADE on the first failure.
        """
        raise NotImplementedError("decision pipeline lands in Phase 3")
