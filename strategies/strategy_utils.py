# strategies/strategy_utils.py
# Signal generation utilities shared across strategies

import pandas as pd
import numpy as np


def crossover_signal(fast: pd.Series, slow: pd.Series) -> pd.Series:
    """
    Return +1 on golden cross, -1 on death cross, 0 otherwise.
    Uses vectorised NumPy diff.
    """
    above = (fast > slow).astype(int)
    raw   = above.diff().fillna(0).astype(int)
    return raw


def threshold_signal(series: pd.Series, lower: float, upper: float) -> pd.Series:
    """
    Generate signals when series exits [lower, upper] band.
    +1 when series crosses up through lower, -1 when crosses down through upper.
    """
    raw = pd.Series(0, index=series.index)
    # BUY: exits oversold (was below lower, now above)
    raw[( series.shift(1) < lower) & (series >= lower)] =  1
    # SELL: exits overbought (was above upper, now below)
    raw[( series.shift(1) > upper) & (series <= upper)] = -1
    return raw


def remove_duplicate_signals(signal: pd.Series) -> pd.Series:
    """
    Remove consecutive duplicate signals so we don't flip repeatedly.
    Keeps only the first signal in a run.
    """
    result = signal.copy()
    prev   = 0
    cleaned = []
    for s in signal.values:
        if s != 0 and s != prev:
            cleaned.append(s)
            prev = s
        else:
            cleaned.append(0)
    return pd.Series(cleaned, index=signal.index)
