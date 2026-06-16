"""Evaluation request/response DTOs (PRD §22)."""

from __future__ import annotations

from pydantic import BaseModel, Field


class TradeIn(BaseModel):
    pnl_fraction: float = Field(..., description="realized return, e.g. 0.02 == +2%")
    rr: float | None = Field(None, description="realized risk:reward")


class EvaluationRequest(BaseModel):
    trades: list[TradeIn]
    periods_per_year: int = 252
