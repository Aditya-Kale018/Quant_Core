# analytics/performance.py
# ─────────────────────────────────────────────────────────────────────────────
# Performance metric computation
# Demonstrates: NumPy vectorisation, list comprehensions, lambda
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import numpy as np
import pandas as pd
from engine.backtester import BacktestResult


def _drawdown_series(equity: np.ndarray) -> np.ndarray:
    """
    Compute drawdown array using NumPy maximum accumulation.
    Demonstrates vectorised NumPy operations.
    """
    peak    = np.maximum.accumulate(equity)
    dd      = (equity - peak) / peak
    return dd


def compute_performance_summary(result: BacktestResult) -> dict:
    """
    Compute full performance metrics from a BacktestResult.

    Returns a dictionary of metrics:
    - Total Return, Annualised Return, Sharpe Ratio, Max Drawdown, etc.

    Demonstrates:
    - NumPy arrays and vectorised operations
    - List comprehensions for filtering returns
    - Lambda for metric ranking
    - Dictionary construction
    """
    equity     = result.equity_curve
    initial    = result.initial_capital
    trade_log  = result.trade_log

    if equity.empty:
        return _empty_metrics(initial)

    # NumPy array
    equity_arr = equity.values.astype(float)
    n          = len(equity_arr)

    # Returns array (NumPy diff)
    daily_ret  = np.diff(equity_arr) / equity_arr[:-1]

    # Total return
    total_ret  = (equity_arr[-1] - initial) / initial

    # Annualised return (CAGR)
    years      = n / 252.0
    ann_ret    = (equity_arr[-1] / initial) ** (1 / max(years, 0.01)) - 1

    # Volatility (annualised standard deviation)
    vol        = float(np.std(daily_ret) * np.sqrt(252)) if len(daily_ret) > 1 else 0.0

    # Sharpe Ratio (assuming risk-free rate = 0)
    mean_ret   = float(np.mean(daily_ret))
    std_ret    = float(np.std(daily_ret))
    sharpe     = (mean_ret / std_ret * np.sqrt(252)) if std_ret > 0 else 0.0

    # Max Drawdown (NumPy)
    dd_arr     = _drawdown_series(equity_arr)
    max_dd     = float(np.min(dd_arr))

    # Calmar Ratio
    calmar     = ann_ret / abs(max_dd) if max_dd != 0 else 0.0

    # Trade-level metrics
    if not trade_log.empty:
        pnls       = trade_log["P&L ($)"].values
        total_trades = len(pnls)

        # List comprehension: filter winning/losing trades
        win_pnls  = [p for p in pnls if p > 0]
        loss_pnls = [p for p in pnls if p <= 0]

        win_rate  = len(win_pnls) / total_trades if total_trades > 0 else 0.0
        avg_win   = float(np.mean(win_pnls))  if win_pnls  else 0.0
        avg_loss  = float(np.mean(loss_pnls)) if loss_pnls else 0.0
        avg_wl    = abs(avg_win / avg_loss) if avg_loss != 0 else float("inf")

        # Lambda: rank top-3 trades by P&L
        top_trades = sorted(list(pnls), key=lambda x: -x)[:3]
    else:
        total_trades = win_rate = avg_win = avg_loss = avg_wl = 0
        top_trades   = []

    return {
        "Initial Capital ($)": initial,
        "Final Portfolio ($)": float(equity_arr[-1]),
        "Total Return":        total_ret,
        "Annualised Return":   ann_ret,
        "Volatility":          vol,
        "Sharpe Ratio":        sharpe,
        "Max Drawdown":        max_dd,
        "Calmar Ratio":        calmar,
        "Total Trades":        total_trades,
        "Win Rate":            win_rate,
        "Avg Win ($)":         avg_win,
        "Avg Loss ($)":        avg_loss,
        "Avg Win/Loss":        avg_wl,
        "Top 3 Trade P&Ls":    top_trades,
        "Bars":                n,
        "Years":               round(years, 2),
    }


def _empty_metrics(initial: float) -> dict:
    """Return zero-filled metrics dictionary for empty backtest."""
    return {
        "Initial Capital ($)": initial,
        "Final Portfolio ($)": initial,
        "Total Return":        0.0,
        "Annualised Return":   0.0,
        "Volatility":          0.0,
        "Sharpe Ratio":        0.0,
        "Max Drawdown":        0.0,
        "Calmar Ratio":        0.0,
        "Total Trades":        0,
        "Win Rate":            0.0,
        "Avg Win ($)":         0.0,
        "Avg Loss ($)":        0.0,
        "Avg Win/Loss":        0.0,
        "Top 3 Trade P&Ls":    [],
        "Bars":                0,
        "Years":               0.0,
    }
