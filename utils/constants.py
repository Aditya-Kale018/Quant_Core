# utils/constants.py
# Global constants for QUANT_CORE Terminal
# Uses: dictionaries, tuples, sets — demonstrating core Python data structures

STRATEGY_MA     = "MA Crossover"
STRATEGY_RSI    = "RSI Strategy"
STRATEGY_RANDOM = "Random Signals"

SIGNAL_BUY  = 1
SIGNAL_SELL = -1
SIGNAL_HOLD = 0

MA_SHORT_WINDOW  = 20
MA_LONG_WINDOW   = 50
RSI_WINDOW       = 14
RSI_OVERSOLD     = 30
RSI_OVERBOUGHT   = 70
INITIAL_CAPITAL  = 100_000.0

# Dictionary: category -> tickers
CATEGORY_TICKERS: dict = {
    "Tech":       ["AAPL", "MSFT", "NVDA", "GOOGL", "META", "TSLA"],
    "Finance":    ["JPM", "GS", "BAC", "MS"],
    "Energy":     ["XOM", "CVX", "BP", "SHEL"],
    "Consumer":   ["AMZN", "WMT", "COST", "NKE"],
    "Healthcare": ["JNJ", "PFE", "MRK", "ABBV"],
    "India":      ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"],
    "Crypto":     ["BTC-USD", "ETH-USD", "SOL-USD"],
    "Custom":     [],
}

# Set: supported strategies
SUPPORTED_STRATEGIES: set = {STRATEGY_MA, STRATEGY_RSI, STRATEGY_RANDOM}

# Tuple: OHLC columns
OHLC_COLUMNS: tuple = ("Open", "High", "Low", "Close", "Volume")

DATA_SOURCE_META: dict = {
    "provider":   "Yahoo Finance",
    "engine_ver": "v2.0.0",
    "currency":   "USD",
}

DEFAULT_GROWTH_RATE  = 0.10
DEFAULT_GROWTH_YEARS = 10
