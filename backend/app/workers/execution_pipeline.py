"""Execution pipeline (PRD §19 lifecycle) — the Phase 4 orchestrator.

Reuses the Phase 3 engines, then for a TRADE decision: sizes the position from
the feature-derived entry/stop/take-profit and places a paper BUY. Lives in
``workers/`` (engines don't orchestrate).
"""

from __future__ import annotations

from decimal import Decimal

from app.core.logging import get_logger
from app.core.result import Result
from app.core.runtime_settings import get_effective_settings
from app.core.units import Money, Percent
from app.engines.consensus.service import ConsensusEngine
from app.engines.decision.service import DecisionEngine
from app.engines.execution.service import ExecutionEngine
from app.engines.features.service import FeatureEngine
from app.engines.portfolio.service import PortfolioEngine
from app.engines.prediction.service import PredictionEngine
from app.engines.risk.service import RiskEngine
from app.engines.sizing.service import SizingEngine
from app.providers.registry import get_provider
from app.schemas.consensus import ModelVote
from app.schemas.marketdata import Interval
from app.workers.context import build_validation_context

_log = get_logger(__name__)


def _levels(fv) -> tuple[Decimal, Decimal, Decimal] | None:
    """Derive (entry, stop, take_profit) from a FeatureVector. None if unusable."""
    if fv.close is None or float(fv.close) <= 0:
        return None
    entry = Decimal(str(fv.close))
    atr = Decimal(str(fv.atr)) if fv.atr and fv.atr > 0 else entry * Decimal("0.02")
    stop = Decimal(str(fv.support)) if fv.support and fv.support > 0 else entry - atr
    tp = Decimal(str(fv.resistance)) if fv.resistance and fv.resistance > entry else entry + atr * Decimal("3")
    if stop >= entry or tp <= entry:
        return None
    return entry, stop, tp


async def run_execution(symbol: str, *, period: str = "1y") -> Result[dict]:
    provider = get_provider()
    feat = FeatureEngine()
    predictor = PredictionEngine()
    consensus_eng = ConsensusEngine()
    portfolio = PortfolioEngine()
    risk_eng = RiskEngine()
    decision_eng = DecisionEngine()
    sizer = SizingEngine()
    executor = ExecutionEngine()

    bars = await provider.get_history(symbol, interval=Interval.D1, period=period)
    if not bars.ok:
        return Result.wait(reason=f"history unavailable: {bars.reason}", symbol=symbol)
    fv = await feat.compute(bars.data)
    if not fv.ok:
        return fv

    preds = await predictor.predict(fv.data)
    if not preds.ok:
        return preds
    votes = [ModelVote(model=p.model, direction=p.direction, confidence=p.confidence) for p in preds.data]
    consensus = await consensus_eng.evaluate(votes)
    if not consensus.ok:
        return consensus

    ctx = await build_validation_context(symbol, bars.data)
    risk = await risk_eng.can_trade(await portfolio.risk_snapshot())
    decision = await decision_eng.decide(
        symbol=symbol,
        features=fv.data,
        consensus=consensus.data,
        risk_unlocked=bool(risk.ok),
        data_tier=int(fv.data.data_tier),
        ctx=ctx,
    )

    result: dict = {
        "symbol": symbol,
        "decision": decision.data.model_dump(),
        "consensus": consensus.data.model_dump(),
    }

    if decision.data.action != "TRADE" or decision.data.direction != "BUY":
        result["executed"] = False
        result["reason"] = f"no execution: action={decision.data.action} dir={decision.data.direction}"
        return Result.success(result, symbol=symbol, executed=False)

    levels = _levels(fv.data)
    if levels is None:
        result["executed"] = False
        result["reason"] = "could not derive valid entry/stop/tp from features"
        return Result.success(result, symbol=symbol, executed=False)

    entry, stop, tp = levels
    s = get_effective_settings()
    plan = await sizer.compute(
        capital=Money.of(s.paper_capital),
        entry=Money.of(entry),
        stop_loss=Money.of(stop),
        take_profit=Money.of(tp),
        risk_pct=Percent.of(s.risk_per_trade_pct),
    )
    if not plan.ok:
        result["executed"] = False
        result["reason"] = f"sizing rejected: {plan.reason}"
        return Result.success(result, symbol=symbol, executed=False)

    order = await executor.buy(symbol, plan.data.shares, limit_price=entry)
    result["executed"] = order.ok
    result["plan"] = {
        "shares": str(plan.data.shares),
        "size": str(plan.data.size),
        "entry": str(entry),
        "stop_loss": str(stop),
        "take_profit": str(tp),
        "risk_reward": str(plan.data.risk_reward),
    }
    result["order"] = order.data.model_dump() if order.ok else {"detail": order.reason}
    if order.ok:
        snap = await portfolio.snapshot()
        result["portfolio"] = snap.data if snap.ok else None
    _log.info("execution.done", symbol=symbol, executed=order.ok, shares=str(plan.data.shares))
    return Result.success(result, symbol=symbol, executed=order.ok)
