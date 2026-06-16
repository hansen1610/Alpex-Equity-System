"""Engine manifest — single hub listing every PRD engine (PRD §9-§22).

Lazy construction so importing this module is cheap. The dashboard and orchestrator
ask here for engine instances; engines never import each other.
"""

from __future__ import annotations

from app.engines._engine_base import Engine

EngineFactory = object  # callable[[], Engine]


def _factories() -> dict[str, EngineFactory]:
    from app.engines.consensus.service import ConsensusEngine
    from app.engines.decision.service import DecisionEngine
    from app.engines.evaluation.service import EvaluationEngine
    from app.engines.execution.service import ExecutionEngine
    from app.engines.features.service import FeatureEngine
    from app.engines.fibonacci.service import FibonacciEngine
    from app.engines.market_intelligence.service import MarketIntelligenceEngine
    from app.engines.nlp_news.service import NlpNewsEngine
    from app.engines.portfolio.service import PortfolioEngine
    from app.engines.prediction.service import PredictionEngine
    from app.engines.ranking.service import RankingEngine
    from app.engines.risk.service import RiskEngine
    from app.engines.scanner.service import ScannerEngine
    from app.engines.sizing.service import SizingEngine

    return {
        "market_intelligence": MarketIntelligenceEngine,
        "scanner": ScannerEngine,
        "features": FeatureEngine,
        "ranking": RankingEngine,
        "prediction": PredictionEngine,
        "consensus": ConsensusEngine,
        "decision": DecisionEngine,
        "risk": RiskEngine,
        "sizing": SizingEngine,
        "execution": ExecutionEngine,
        "fibonacci": FibonacciEngine,
        "nlp_news": NlpNewsEngine,
        "portfolio": PortfolioEngine,
        "evaluation": EvaluationEngine,
    }


def engine_names() -> list[str]:
    return sorted(_factories().keys())


def get_engine(name: str) -> Engine:
    factories = _factories()
    if name not in factories:
        raise KeyError(f"unknown engine: {name}")
    return factories[name]()
