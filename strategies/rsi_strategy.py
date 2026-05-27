# strategies/rsi_strategy.py
# RSI (Relative Strength Index) mean-reversion strategy:
#   BUY  when RSI exits oversold territory (crosses back above *oversold*)
#   SELL when RSI exits overbought territory (crosses back below *overbought*)

import pandas as pd
import ta
from utils.constants import RSI_WINDOW, RSI_OVERSOLD, RSI_OVERBOUGHT
from strategies.strategy_utils import threshold_signal, remove_duplicate_signals


def compute_rsi(
    df: pd.DataFrame,
    window: int = RSI_WINDOW,
) -> pd.DataFrame:
    """
    Compute RSI via the *ta* library and append it as column 'RSI'.
    Uses Wilder's smoothed moving average (standard RSI definition).
    """
    df = df.copy()
    df["RSI"] = ta.momentum.RSIIndicator(
        close=df["Close"],
        window=window,
        fillna=False,
    ).rsi()
    return df


def generate_signals(
    df: pd.DataFrame,
    window: int = RSI_WINDOW,
    oversold: float = RSI_OVERSOLD,
    overbought: float = RSI_OVERBOUGHT,
) -> pd.DataFrame:
    """
    Apply the RSI strategy to *df*.

    Adds columns:
        'RSI'    – RSI oscillator value (0–100)
        'Signal' – +1 BUY / -1 SELL / 0 HOLD

    A BUY  fires when RSI *exits* oversold  (RSI crosses UP through *oversold*).
    A SELL fires when RSI *exits* overbought (RSI crosses DOWN through *overbought*).
    """
    df = compute_rsi(df, window)

    raw_signal = threshold_signal(df["RSI"], lower=oversold, upper=overbought)
    df["Signal"] = remove_duplicate_signals(raw_signal)

    return df
