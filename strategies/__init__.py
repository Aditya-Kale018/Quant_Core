# strategies/__init__.py
from .moving_average   import generate_signals as ma_signals
from .rsi_strategy     import generate_signals as rsi_signals
from .random_strategy  import generate_signals as random_signals
from .strategy_utils   import crossover_signal, threshold_signal, remove_duplicate_signals
