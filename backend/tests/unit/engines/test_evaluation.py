"""Unit tests for evaluation metrics (PRD §22)."""

from __future__ import annotations

import pytest

from app.engines.evaluation.metrics import (
    Trade,
    evaluate,
    max_drawdown,
    profit_factor,
    sharpe_ratio,
    win_rate,
)


def test_win_rate():
    trades = [Trade(0.02), Trade(-0.01), Trade(0.03)]
    assert win_rate(trades) == pytest.approx(100 * 2 / 3, rel=1e-2)


def test_profit_factor():
    trades = [Trade(0.06), Trade(-0.02), Trade(-0.01)]
    assert profit_factor(trades) == pytest.approx(2.0)  # 0.06 / 0.03


def test_max_drawdown():
    # equity: 1.0 -> 1.1 -> 0.88 -> 0.924 ; peak 1.1, trough 0.88 -> dd = 0.22/1.1 = 0.20
    trades = [Trade(0.1), Trade(-0.2), Trade(0.05)]
    assert max_drawdown(trades) == pytest.approx(0.20, rel=1e-2)


def test_sharpe_positive_for_varied_gains():
    trades = [Trade(0.02), Trade(0.01), Trade(0.03), Trade(0.015), Trade(0.025)]
    assert sharpe_ratio(trades) > 0


def test_sharpe_zero_on_constant_returns():
    assert sharpe_ratio([Trade(0.01)] * 20) == 0.0  # zero variance


def test_evaluate_has_all_keys():
    m = evaluate([Trade(0.02, rr=2.0), Trade(-0.01, rr=1.0)])
    for key in ("win_rate", "profit_factor", "sharpe_ratio", "sortino_ratio",
                "average_rr", "max_drawdown", "expectancy", "n_trades"):
        assert key in m
    assert m["n_trades"] == 2.0
