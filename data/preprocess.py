import pandas as pd
import numpy as np


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    if df.empty:
        return df


    required = [c for c in ["Open", "High", "Low", "Close"] if c in df.columns]
    df.dropna(subset=required, inplace=True)


    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df.dropna(subset=required, inplace=True)

    # Vectorised returns using NumPy
    close = df["Close"].values.astype(float)
    log_returns = np.diff(np.log(close), prepend=np.nan)
    df["LogReturns"] = log_returns
    df["Returns"]    = df["Close"].pct_change()

    # Cumulative return (NumPy cumulative product)
    daily_ret = df["Returns"].fillna(0).values
    df["Cum_Return"] = np.cumprod(1 + daily_ret)

    df.sort_index(inplace=True)
    return df


def clean_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw OHLCV data by removing invalid rows and ensuring numeric dtypes.
    Returns a clean DataFrame with negative prices removed.
    """
    df = df.copy()
    cols = [c for c in ["Open", "High", "Low", "Close", "Volume"] if c in df.columns]
    df[cols] = df[cols].apply(pd.to_numeric, errors="coerce")
    df = df.dropna(subset=[c for c in ["Open", "High", "Low", "Close"] if c in df.columns])
    df = df[(df["Open"] >= 0) & (df["High"] >= 0) & (df["Low"] >= 0) & (df["Close"] >= 0)]
    return df


def add_returns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add return columns to OHLCV data.
    Returns a DataFrame with 'Returns' and 'LogReturns' columns.
    """
    df = df.copy()
    if "Close" not in df.columns:
        return df
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
    df["Returns"] = df["Close"].pct_change()
    df["LogReturns"] = np.log(df["Close"]).diff()
    return df
