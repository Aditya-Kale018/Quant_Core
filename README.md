# QUANT_CORE Terminal v2.0

Professional quant backtesting dashboard built with Streamlit.

## Installation

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Features

- **MA Crossover** — Golden/Death cross strategy
- **RSI Strategy** — Mean-reversion oscillator
- **Random Signals** — Benchmark comparison
- **Strategy Comparison** — Side-by-side MA vs RSI vs Random
- **PDF Export** — Institutional-grade report with charts
- **Compound Growth** — Recursive projection calculator
- **Ticker Categories** — Tech, Finance, Energy, Consumer, Healthcare, India, Crypto

## Python Concepts Demonstrated

| Concept | Location |
|---------|----------|
| File Handling | `data/fetch_data.py`, `reports/pdf_exporter.py` |
| PDF Generation | `reports/pdf_exporter.py` (FPDF2 + Matplotlib) |
| Random Module | `strategies/random_strategy.py` |
| Lists/Dicts/Sets/Tuples | `utils/constants.py`, `analytics/performance.py` |
| List Comprehensions | Throughout analytics and formatting |
| Lambda Functions | `engine/backtester.py`, `dashboard/tables.py` |
| Recursion | `BacktestEngine.compound_growth()` |
| NumPy | `analytics/performance.py`, `dashboard/charts.py` |
| Matplotlib | `reports/pdf_exporter.py` (static PNG export) |
| OOP / Dataclasses | `engine/backtester.py` |

## Architecture

```
app.py                  ← Main Streamlit app
data/
  fetch_data.py         ← yfinance + file caching
  preprocess.py         ← NumPy data cleaning
strategies/
  moving_average.py     ← MA Crossover
  rsi_strategy.py       ← RSI Mean-Reversion
  random_strategy.py    ← Random benchmark
  strategy_utils.py     ← Shared signal utilities
engine/
  backtester.py         ← Core backtest engine + recursion
analytics/
  performance.py        ← Performance metrics (NumPy)
dashboard/
  charts.py             ← Plotly charts
  tables.py             ← Trade log rendering
reports/
  pdf_exporter.py       ← FPDF2 + Matplotlib PDF export
utils/
  constants.py          ← Global config (dict/set/tuple)
  formatting.py         ← Lambda-based formatters
```
