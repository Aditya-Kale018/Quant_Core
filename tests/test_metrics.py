# tests/test_metrics.py
import pandas as pd
import numpy as np
import pytest
from analytics.metrics import (
    total_return, sharpe_ratio, max_drawdown,
    volatility, win_rate,
)


def make_equity(values: list) -> pd.Series:
    idx = pd.date_range("2020-01-01", periods=len(values), freq="B")
    return pd.Series(values, index=idx)


def test_total_return_positive():
    assert total_return(12_000, 10_000) == pytest.approx(0.2)


def test_total_return_negative():
    assert total_return(8_000, 10_000) == pytest.approx(-0.2)


def test_total_return_zero_denominator():
    assert total_return(10_000, 0) == 0.0


def test_sharpe_flat_returns_zero():
    # Constant equity → zero daily returns → std=0 → Sharpe=0
    pv = make_equity([10_000] * 100)
    assert sharpe_ratio(pv) == 0.0


def test_max_drawdown_is_negative():
    pv = make_equity([100, 110, 90, 95, 105])
    assert max_drawdown(pv) < 0


def test_max_drawdown_no_drawdown():
    # Monotonically increasing → drawdown = 0
    pv = make_equity([100, 110, 120, 130])
    assert max_drawdown(pv) == pytest.approx(0.0)


def test_win_rate():
    trades = pd.DataFrame({
        "P&L ($)": [100, -50, 200, -30, 150],
    })
    assert win_rate(trades) == pytest.approx(0.6)


def test_win_rate_empty():
    assert win_rate(pd.DataFrame()) == 0.0
