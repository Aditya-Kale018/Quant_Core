# strategies/moving_average.py
# Moving Average Crossover strategy:
#   BUY  when short MA crosses above long MA (golden cross)
#   SELL when short MA crosses below long MA (death cross)

import pandas as pd
from utils.constants import MA_SHORT_WINDOW, MA_LONG_WINDOW
from strategies.strategy_utils import remove_duplicate_signals


def compute_moving_averages(
    df: pd.DataFrame,
    short_window: int = MA_SHORT_WINDOW,
    long_window: int = MA_LONG_WINDOW,
) -> pd.DataFrame:
    """
    Append short/long simple moving average columns to *df*.

    Returns a copy of *df* with extra columns:
        'MA_Short'  – short-window SMA of Close
        'MA_Long'   – long-window SMA of Close
    """
    df = df.copy()
    df["MA_Short"] = df["Close"].rolling(window=short_window, min_periods=short_window).mean()
    df["MA_Long"]  = df["Close"].rolling(window=long_window,  min_periods=long_window).mean()
    return df


def generate_signals(
    df: pd.DataFrame,
    short_window: int = MA_SHORT_WINDOW,
    long_window: int = MA_LONG_WINDOW,
) -> pd.DataFrame:
    """
    Apply the Moving Average Crossover strategy to *df*.

    Adds columns:
        'MA_Short'  – short SMA
        'MA_Long'   – long SMA
        'Signal'    – raw crossover signal (+1 BUY / -1 SELL / 0 HOLD)

    Only rows where both MAs are available (i.e. after the warm-up period)
    will produce non-zero signals.
    """
    df = compute_moving_averages(df, short_window, long_window)

    # Vectorised crossover: diff of the boolean (fast > slow)
    above = (df["MA_Short"] > df["MA_Long"]).astype(int)
    raw_signal = above.diff().fillna(0).astype(int)  # +1 or -1 on cross, 0 otherwise

    # Remove back-to-back identical actions so positions are toggled cleanly
    df["Signal"] = remove_duplicate_signals(raw_signal)

    return df
