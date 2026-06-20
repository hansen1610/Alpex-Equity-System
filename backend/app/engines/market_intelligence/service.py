"""Market intelligence engine (PRD §9).

Index trend (aggregate of the ranked universe), market breadth (advance/decline),
and sector rotation — all derived from the latest ranking cycle. Foreign flow,
broker activity, and institutional participation need Tier-1/4 feeds that aren't
wired yet, so they surface as None (anti-hallucination: never invented).
"""

from __future__ import annotations

from statistics import mean

from app.core.db import get_session_factory
from app.core.result import Result
from app.db.repositories import ranking_repo
from app.engines._engine_base import EngineHealth, StubEngine

INDEX_UNIVERSE = ("IHSG", "LQ45", "IDX80")
SECTORS = (
    "banking", "energy", "coal", "nickel", "technology", "consumer", "healthcare", "property",
)


def assess_from_rows(rows: list[dict]) -> dict:
    """Pure: ``[{trend, score, sector}, ...]`` -> market assessment dict."""
    n = len(rows)
    if n == 0:
        return {}
    bull = [r for r in rows if r["trend"] == "bullish"]
    bear = [r for r in rows if r["trend"] == "bearish"]
    neutral = n - len(bull) - len(bear)
    ad_ratio = round(len(bull) / len(bear), 2) if bear else float("inf")

    sector_stats: dict[str, dict] = {}
    for r in rows:
        sec = r.get("sector")
        if not sec:
            continue
        d = sector_stats.setdefault(sec, {"n": 0, "bullish": 0, "scores": []})
        d["n"] += 1
        d["scores"].append(r["score"])
        if r["trend"] == "bullish":
            d["bullish"] += 1
    rotation = [
        {
            "sector": s,
            "n": d["n"],
            "bullish": d["bullish"],
            "avg_score": round(mean(d["scores"]), 1),
        }
        for s, d in sector_stats.items()
    ]
    rotation.sort(key=lambda x: x["avg_score"], reverse=True)

    return {
        "breadth": {
            "advancers": len(bull),
            "decliners": len(bear),
            "neutral": neutral,
            "ad_ratio": ad_ratio,
            "bullish_pct": round(100.0 * len(bull) / n, 1),
        },
        "index_trend": "bullish" if len(bull) > len(bear) else ("bearish" if len(bear) > len(bull) else "neutral"),
        "sector_rotation": rotation[:8],
        # Tier-1/4 feeds not wired — honest None, never fabricated (PRD §8)
        "foreign_flow": None,
        "broker_activity": None,
        "institutional": None,
        "partial": True,
    }


class MarketIntelligenceEngine(StubEngine):
    name = "market_intelligence"

    async def assess(self) -> Result[dict]:
        """Assess the market from the latest ranking cycle."""
        factory = get_session_factory()
        async with factory() as session:
            rows = await ranking_repo.latest_with_sector(session, 100)
            await session.commit()
        if not rows:
            return Result.insufficient(reason="no scan data; run a scan first")

        flat = [
            {"trend": r.trend_direction, "score": float(r.score), "sector": sec}
            for r, _sym, sec in rows
        ]
        assessment = assess_from_rows(flat)
        assessment["universe"] = len(rows)
        return Result.success(assessment, universe=len(rows))

    async def healthcheck(self) -> EngineHealth:
        return EngineHealth(status="ok", detail="breadth + index trend + sector rotation (foreign flow pending)")
