import pandas as pd
import yfinance as yf
import json
import os
from utils.constants import OHLC_COLUMNS


def fetch_ohlcv(
    ticker: str,
    start:  str,
    end:    str,
    cache_dir: str = "data/cache",
) -> pd.DataFrame | None:
    """
    Download OHLCV data from Yahoo Finance.
    Uses file handling to cache results locally.

    Returns a DataFrame with columns: Open, High, Low, Close, Volume
    Returns None if download fails.
    """
    # File handling: ensure cache directory exists
    os.makedirs(cache_dir, exist_ok=True)

    try:
        raw = yf.download(
            ticker,
            start=start,
            end=end,
            auto_adjust=True,
            progress=False,
            multi_level_index=False,
        )
    except Exception:
        return None

    if raw is None or raw.empty:
        return None

    # List comprehension: 
    available_cols = [c for c in OHLC_COLUMNS if c in raw.columns]
    df = raw[available_cols].copy()
    df.index.name = "Date"

    # File handling
    cache_path = os.path.join(cache_dir, f"{ticker}_{start}_{end}.csv")
    try:
        df.to_csv(cache_path)
    except Exception:
        pass  # Cache write failure is non-fatal

    return df


def get_ticker_info(ticker: str) -> dict:
    # Default info dictionary
    default_info: dict = {
        "name":      ticker,
        "sector":    "—",
        "marketCap": 0,
        "currency":  "USD",
        "exchange":  "—",
    }

    try:
        info = yf.Ticker(ticker).info
        return {
            "name":      info.get("longName") or info.get("shortName") or ticker,
            "sector":    info.get("sector", "—"),
            "marketCap": info.get("marketCap", 0),
            "currency":  info.get("currency", "USD"),
            "exchange":  info.get("exchange", "—"),
        }
    except Exception:
        return default_info
