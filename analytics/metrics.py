# analytics/metrics.py
# ─────────────────────────────────────────────────────────────────────────────
# Metric helpers for QUANT_CORE Terminal.
# Provides standalone performance functions used by tests and analytics.
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import numpy as np
import pandas as pd


def total_return(final_value: float, initial_value: float) -> float:
    """Compute total return as a fraction of initial capital."""
    if initial_value == 0:
        return 0.0
    return (final_value - initial_value) / initial_value


def sharpe_ratio(portfolio_values: pd.Series, risk_free_rate: float = 0.0) -> float:
    """Compute annualised Sharpe ratio assuming 252 trading days."""
    if portfolio_values.empty:
        return 0.0
    prices = portfolio_values.astype(float).values
    returns = np.diff(prices) / prices[:-1]
    if len(returns) < 2 or np.std(returns) == 0.0:
        return 0.0
    excess = returns - risk_free_rate / 252.0
    return float(np.mean(excess) / np.std(excess) * np.sqrt(252))


def max_drawdown(portfolio_values: pd.Series) -> float:
    """Compute the maximum drawdown as the largest peak-to-trough loss."""
    if portfolio_values.empty:
        return 0.0
    values = portfolio_values.astype(float).values
    peak = np.maximum.accumulate(values)
    drawdowns = (values - peak) / peak
    return float(np.min(drawdowns)) if len(drawdowns) > 0 else 0.0


def volatility(portfolio_values: pd.Series) -> float:
    """Compute annualised volatility of daily returns from equity series."""
    if portfolio_values.empty:
        return 0.0
    values = portfolio_values.astype(float).values
    returns = np.diff(values) / values[:-1]
    if len(returns) < 2:
        return 0.0
    return float(np.std(returns) * np.sqrt(252))


def win_rate(trade_log: pd.DataFrame) -> float:
    """Return the win rate for trades in a trade log DataFrame."""
    if trade_log.empty or "P&L ($)" not in trade_log.columns:
        return 0.0
    trades = trade_log["P&L ($)"].astype(float).values
    if len(trades) == 0:
        return 0.0
    wins = np.sum(trades > 0)
    return float(wins / len(trades))
