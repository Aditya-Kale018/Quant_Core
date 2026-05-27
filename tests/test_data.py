# tests/test_data.py
import pandas as pd
import numpy as np
import pytest
from data.preprocess import clean_ohlcv, add_returns, preprocess


def make_ohlcv(n: int = 100) -> pd.DataFrame:
    idx = pd.date_range("2020-01-01", periods=n, freq="B")
    price = 100 + np.cumsum(np.random.randn(n) * 0.5)
    df = pd.DataFrame({
        "Open":   price * 0.99,
        "High":   price * 1.01,
        "Low":    price * 0.98,
        "Close":  price,
        "Volume": np.random.randint(1_000_000, 5_000_000, n),
    }, index=idx)
    df.index.name = "Date"
    return df


def test_clean_ohlcv_no_negatives():
    df = make_ohlcv()
    df.loc[df.index[5], "Close"] = -1   # introduce bad value
    cleaned = clean_ohlcv(df)
    assert (cleaned["Close"] >= 0).all()


def test_add_returns_first_row_nan():
    df = make_ohlcv()
    result = add_returns(df)
    assert pd.isna(result["Returns"].iloc[0])


def test_preprocess_returns_columns():
    df = make_ohlcv()
    result = preprocess(df)
    assert "Returns"    in result.columns
    assert "LogReturns" in result.columns


def test_preprocess_empty():
    result = preprocess(pd.DataFrame())
    assert result.empty
