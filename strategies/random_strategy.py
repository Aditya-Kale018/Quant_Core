# strategies/random_strategy.py
# ─────────────────────────────────────────────────────────────────────────────
# Random signal generator — demonstrates Python random module
# Used for benchmarking: compare random vs systematic strategies
# ─────────────────────────────────────────────────────────────────────────────

import random
import pandas as pd
from strategies.strategy_utils import remove_duplicate_signals


def generate_signals(
    df: pd.DataFrame,
    seed: int = 42,
    signal_probability: float = 0.05,
) -> pd.DataFrame:
    """
    Generate random BUY/SELL signals at approximately `signal_probability` rate.

    Demonstrates:
    - random module (random.seed, random.random, random.choice)
    - list comprehensions
    - pandas Series construction

    Args:
        df: OHLCV DataFrame
        seed: random seed for reproducibility
        signal_probability: approx fraction of bars that get a signal (default 5%)

    Returns:
        df copy with 'Signal' column
    """
    random.seed(seed)
    n = len(df)

    # List comprehension + random module to generate raw signals
    raw_signals = [
        random.choice([1, -1]) if random.random() < signal_probability else 0
        for _ in range(n)
    ]

    df = df.copy()
    raw_series  = pd.Series(raw_signals, index=df.index)
    df["Signal"] = remove_duplicate_signals(raw_series)

    return df
