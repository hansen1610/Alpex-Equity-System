"""Decision pipeline (PRD §13-§15) — the Phase 3 orchestrator.

Sequences: provider -> features -> predict -> consensus -> risk gate -> decision,
and persists per-model signals. Lives in ``workers/`` (engines don't orchestrate).
"""

from __future__ import annotations

from datetime import UTC, datetime

from app.core.db import get_session_factory
from app.core.logging import get_logger
from app.core.result import Result
from app.core.runtime_settings import get_effective_settings
from app.db.repositories import instrument_repo, signal_repo
from app.engines.consensus.service import ConsensusEngine
from app.engines.decision.service import DecisionEngine
from app.engines.features.service import FeatureEngine
from app.engines.portfolio.service import PortfolioEngine
from app.engines.prediction.service import PredictionEngine
from app.engines.risk.service import RiskEngine
from app.providers.registry import get_provider
from app.schemas.consensus import ModelVote
from app.schemas.decision import DecisionBundle
from app.schemas.marketdata import Interval
from app.workers.context import build_validation_context

_log = get_logger(__name__)


async def run_decision(symbol: str, *, period: str = "1y", persist: bool = True) -> Result[DecisionBundle]:
    provider = get_provider()
    feat = FeatureEngine()
    predictor = PredictionEngine()
    consensus_eng = ConsensusEngine()
    risk_eng = RiskEngine()
    decision_eng = DecisionEngine()
    cycle_ts = datetime.now(UTC)

    bars_res = await provider.get_history(symbol, interval=Interval.D1, period=period)
    if not bars_res.ok:
        return Result.wait(reason=f"history unavailable: {bars_res.reason}", symbol=symbol)

    fv = await feat.compute(bars_res.data)
    if not fv.ok:
        return fv  # INSUFFICIENT_DATA

    preds = await predictor.predict(fv.data)
    if not preds.ok:
        return preds  # e.g. no trained models -> INSUFFICIENT_DATA

    votes = [ModelVote(model=p.model, direction=p.direction, confidence=p.confidence) for p in preds.data]
    consensus = await consensus_eng.evaluate(votes)
    if not consensus.ok:
        return consensus

    ctx = await build_validation_context(symbol, bars_res.data)
    risk = await risk_eng.can_trade(await PortfolioEngine().risk_snapshot())
    decision = await decision_eng.decide(
        symbol=symbol,
        features=fv.data,
        consensus=consensus.data,
        risk_unlocked=bool(risk.ok),
        data_tier=int(fv.data.data_tier),
        ctx=ctx,
    )

    if persist:
        factory = get_session_factory()
        async with factory() as session:
            inst = await instrument_repo.get_or_create_instrument(session, symbol)
            rows = [
                {
                    "instrument_id": inst.id,
                    "ts": cycle_ts,
                    "model": p.model,
                    "direction": p.direction,
                    "confidence": p.confidence,
                    "expected_return": p.expected_return,
                    "expected_risk": p.expected_risk,
                    "data_tier": int(fv.data.data_tier),
                }
                for p in preds.data
            ]
            await signal_repo.upsert_signals(session, rows)
            await session.commit()

    # ── composite signal (Trend wt% + AI wa% + Fibonacci wf%) ──
    from app.engines.fibonacci.service import FibonacciEngine
    from app.engines.signal.composite import (
        ai_score,
        compute_composite,
        fib_score,
        trend_score,
    )
    from app.schemas.decision import SignalComposite

    fib_engine = FibonacciEngine()
    fib_setup_res = await fib_engine.analyze(
        bars_res.data,
        adx=fv.data.adx,
        ema_stack_bullish=(
            fv.data.ema20 is not None and fv.data.ema50 is not None and fv.data.ema200 is not None
            and fv.data.ema20 > fv.data.ema50 > fv.data.ema200
        ),
        market_structure=fv.data.market_structure,
        ai_direction=consensus.data.direction,
        breadth_positive=ctx.breadth_positive,
        sector_leading=ctx.sector_leading,
    )
    fib_setup = fib_setup_res.data if fib_setup_res.ok else None

    s = get_effective_settings()
    t_score = trend_score(fv.data)
    a_score = ai_score(consensus.data)
    f_score = fib_score(fib_setup)
    composite_val = compute_composite(
        t_score, a_score, f_score,
        wt=s.signal_weight_trend, wa=s.signal_weight_ai, wf=s.signal_weight_fib,
    )
    signal = SignalComposite(
        trend_score=round(t_score, 2),
        ai_score=round(a_score, 2),
        fib_score=round(f_score, 2),
        composite=composite_val,
        weights={
            "trend": s.signal_weight_trend,
            "ai": s.signal_weight_ai,
            "fib": s.signal_weight_fib,
        },
    )

    bundle = DecisionBundle(
        symbol=symbol,
        decision=decision.data,
        consensus=consensus.data,
        predictions=preds.data,
        signal=signal,
        fib=fib_setup,
    )
    _log.info(
        "decision.pipeline_done",
        symbol=symbol,
        action=decision.data.action,
        grade=decision.data.grade,
        agree=consensus.data.agree,
    )
    return Result.success(bundle, symbol=symbol)
