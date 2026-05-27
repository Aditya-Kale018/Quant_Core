# tests/test_backtester.py
import pandas as pd
import numpy as np
import pytest
from engine.backtester import BacktestEngine
from utils.constants import INITIAL_CAPITAL, SIGNAL_BUY, SIGNAL_SELL


def make_signal_df() -> pd.DataFrame:
    """Craft a simple alternating BUY/SELL signal frame."""
    idx = pd.date_range("2020-01-01", periods=20, freq="B")
    prices = [100 + i for i in range(20)]
    signals = [0] * 20
    signals[2]  = SIGNAL_BUY
    signals[8]  = SIGNAL_SELL
    signals[12] = SIGNAL_BUY
    signals[18] = SIGNAL_SELL
    return pd.DataFrame({
        "Open": prices, "High": prices, "Low": prices,
        "Close": prices, "Volume": 1_000_000, "Signal": signals,
    }, index=idx)


def test_backtest_returns_result():
    engine = BacktestEngine(INITIAL_CAPITAL)
    df = make_signal_df()
    result = engine.run(df)
    assert result is not None
    assert not result.equity_curve.empty


def test_two_trades_logged():
    engine = BacktestEngine(INITIAL_CAPITAL)
    df = make_signal_df()
    result = engine.run(df)
    # We have 2 complete BUY→SELL cycles
    assert len(result.trade_log) == 2


def test_portfolio_grows_on_rising_prices():
    engine = BacktestEngine(INITIAL_CAPITAL)
    df = make_signal_df()
    result = engine.run(df)
    assert result.final_value > INITIAL_CAPITAL


def test_empty_dataframe_handled():
    engine = BacktestEngine(INITIAL_CAPITAL)
    result = engine.run(pd.DataFrame())
    assert result.equity_curve.empty
