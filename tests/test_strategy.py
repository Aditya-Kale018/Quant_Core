# tests/test_strategy.py
import pandas as pd
import numpy as np
import pytest
from strategies.moving_average import generate_signals as ma_signals
from strategies.rsi_strategy   import generate_signals as rsi_signals
from utils.constants import SIGNAL_BUY, SIGNAL_SELL


def make_ohlcv(n: int = 200) -> pd.DataFrame:
    np.random.seed(42)
    idx = pd.date_range("2020-01-01", periods=n, freq="B")
    price = 100 + np.cumsum(np.random.randn(n))
    df = pd.DataFrame({
        "Open":  price, "High": price * 1.01,
        "Low":   price * 0.99, "Close": price,
        "Volume": 1_000_000,
    }, index=idx)
    df.index.name = "Date"
    return df


def test_ma_signals_columns():
    df = make_ohlcv()
    out = ma_signals(df)
    assert "MA_Short" in out.columns
    assert "MA_Long"  in out.columns
    assert "Signal"   in out.columns


def test_ma_signals_only_buy_sell():
    df = make_ohlcv()
    out = ma_signals(df)
    unique = set(out["Signal"].unique())
    assert unique.issubset({-1, 0, 1})


def test_rsi_range():
    df = make_ohlcv(300)
    out = rsi_signals(df)
    rsi_vals = out["RSI"].dropna()
    assert (rsi_vals >= 0).all() and (rsi_vals <= 100).all()


def test_rsi_signal_column_exists():
    df = make_ohlcv(300)
    out = rsi_signals(df)
    assert "Signal" in out.columns
