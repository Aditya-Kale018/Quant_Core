<div align="center">

# ⬡ QUANT_CORE

### Advanced Quantitative Trading Analytics Terminal

*A professional-grade backtesting engine and strategy analytics dashboard built entirely in Python — featuring modular strategy architecture, institutional-quality risk metrics, and a custom-designed dark terminal UI.*

---

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32%2B-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-150458?style=flat-square&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.26%2B-013243?style=flat-square&logo=numpy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.18%2B-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-00E0A4?style=flat-square)

</div>

---

## 📌 Overview

**QUANT_CORE** is a full-stack quantitative trading analytics terminal built using Python and Streamlit. It fetches historical OHLCV market data for any equity or crypto ticker, applies systematic trading strategies — Moving Average Crossover, RSI Mean-Reversion, or a seeded Random benchmark — and runs a complete event-driven backtest over the selected date range.

The dashboard surfaces institutional-grade performance metrics including Sharpe Ratio, Maximum Drawdown, Calmar Ratio, Profit Factor, Expectancy per Trade, and Kelly Criterion, alongside interactive Plotly charts (candlestick with signal overlays, equity curve, monthly returns heatmap) and a one-click PDF report export.

The project was developed as part of a **First Year Engineering Python Course** to demonstrate advanced Python concepts — OOP, recursion, NumPy vectorisation, lambda functions, list comprehensions, and file handling — in the context of a real-world, production-style software application.

---

## ✦ Features

### 📊 Strategy Engine
- **Moving Average Crossover** — Golden cross (BUY) / Death cross (SELL) using configurable short and long SMA windows. Fully vectorised using NumPy `diff` on the boolean crossover series.
- **RSI Mean-Reversion** — Wilder's smoothed RSI via the `ta` library. Fires BUY when RSI exits the oversold zone and SELL when it exits overbought. Thresholds and lookback period are configurable via sidebar sliders.
- **Random Signal Benchmark** — Seeded random BUY/SELL signals at a configurable signal probability (default 5%). Used as a statistical baseline to evaluate whether systematic strategies add alpha over chance.

### 📈 Backtesting Engine
- Event-driven simulation operating on daily OHLCV bars
- Tracks full position lifecycle: entry date, entry price, exit date, exit price, P&L per trade
- Generates a continuous equity curve from trade history
- Exposes a `compound_growth()` static method implemented via recursion for multi-year projections
- Handles empty DataFrames and edge cases gracefully

### 🧮 Performance Analytics
- **Primary KPIs:** Total Return, Sharpe Ratio, Win Rate, Maximum Drawdown
- **Secondary metrics:** Annualised Return, Annualised Volatility, Final Portfolio Value, Calmar Ratio
- **Advanced metrics:** Profit Factor, Average Hold Duration, Expectancy per Trade, Kelly Criterion fraction
- **Strategy Comparison panel:** All three strategies are run simultaneously on the same data and ranked by Sharpe Ratio using a lambda comparator
- **Compound Growth Projection:** Recursive forward projection over 1, 2, 3, 5, 10, 15, and 20-year horizons

### 📉 Visualisations
- **Candlestick chart** with BUY/SELL signal overlay (Plotly)
- **Equity curve** with initial capital baseline reference line (Plotly)
- **Monthly returns heatmap** — month × year grid, colour-coded by return magnitude (Plotly)
- All charts rendered in a custom IBM Plex Mono dark terminal theme (`#0A0D14` background, `#00E0A4` accent)

### 📄 PDF Report Export
- One-click institutional-quality PDF generation via `fpdf2` + `Matplotlib`
- Report includes performance summary table, equity curve chart embed, and trade log
- Downloaded as `{TICKER}_{DATE}_quant_report.pdf`
- Auto-detects and upgrades legacy `fpdf` v1 installations at startup

### 🖥 Terminal UI
- Full custom CSS quant-terminal theme injected via `st.markdown`
- IBM Plex Mono (monospace data) + IBM Plex Sans (body) typography
- Sticky top bar with animated live status indicator
- Sectioned sidebar with category-grouped ticker selection (Tech, Finance, Energy, Consumer, Healthcare, India, Crypto, Custom)
- Fixed bottom navigation bar
- Responsive KPI card grid with hover accent highlights
- Themed Streamlit widgets (selects, sliders, date pickers, number inputs) matching the terminal palette

### 🧪 Test Suite
- `pytest`-based unit tests across three modules
- `tests/test_strategy.py` — validates MA and RSI signal column presence and value ranges
- `tests/test_metrics.py` — validates total return, Sharpe, drawdown, volatility, and win rate calculations
- `tests/test_backtester.py` — validates trade log count, portfolio growth on rising prices, and empty DataFrame handling

---

## 🛠 Tech Stack

| Technology | Version | Role |
|---|---|---|
| **Python** | 3.10+ | Core language |
| **Streamlit** | ≥ 1.32.0 | Web application framework and UI rendering |
| **Pandas** | ≥ 2.0.0 | OHLCV data manipulation, trade log, equity curve |
| **NumPy** | ≥ 1.26.0 | Vectorised returns, drawdown, volatility calculations |
| **Plotly** | ≥ 5.18.0 | Interactive candlestick, equity curve, and heatmap charts |
| **yfinance** | ≥ 0.2.36 | Yahoo Finance OHLCV data fetching |
| **ta** | ≥ 0.11.0 | Technical Analysis library (RSI via Wilder's SMMA) |
| **fpdf2** | ≥ 2.7.9 | PDF report generation (fpdf2, not legacy fpdf v1) |
| **Matplotlib** | ≥ 3.8.0 | Static chart rendering embedded into PDF reports |
| **SciPy** | ≥ 1.12.0 | Statistical utilities for performance computations |
| **pytest** | ≥ 8.0.0 | Unit test framework |

---

## 🗂 Project Architecture

```
QUANT_CORE/
│
├── app.py                        # Streamlit entry point — UI, sidebar, pipeline orchestration
│
├── data/
│   ├── fetch_data.py             # yfinance OHLCV fetcher + ticker metadata (get_ticker_info)
│   └── preprocess.py             # Data cleaning, type coercion, forward-fill, index normalisation
│
├── strategies/
│   ├── __init__.py               # Public API: ma_signals, rsi_signals, random_signals
│   ├── moving_average.py         # SMA crossover — compute_moving_averages(), generate_signals()
│   ├── rsi_strategy.py           # RSI mean-reversion — compute_rsi(), generate_signals()
│   ├── random_strategy.py        # Seeded random benchmark — generate_signals()
│   └── strategy_utils.py         # Shared utils: crossover_signal(), threshold_signal(), remove_duplicate_signals()
│
├── engine/
│   └── backtester.py             # BacktestEngine class — run(), compound_growth() (recursive static method)
│
├── analytics/
│   ├── metrics.py                # Pure functions: total_return, sharpe_ratio, max_drawdown, volatility, win_rate
│   └── performance.py            # compute_performance_summary() — aggregates all metrics into a dict
│
├── dashboard/
│   ├── charts.py                 # candlestick_chart(), equity_curve_chart(), monthly_returns_heatmap()
│   └── tables.py                 # render_trade_table() — styled Streamlit dataframe for execution log
│
├── reports/
│   └── pdf_exporter.py           # generate_pdf_report() — FPDF2 + Matplotlib PDF builder
│
├── utils/
│   ├── constants.py              # INITIAL_CAPITAL, strategy labels, RSI/MA defaults, CATEGORY_TICKERS
│   └── formatting.py             # fmt_currency(), fmt_percent(), fmt_ratio() — lambda-based formatters
│
├── tests/
│   ├── test_strategy.py          # MA/RSI signal generation tests
│   ├── test_metrics.py           # Analytics metric unit tests
│   └── test_backtester.py        # Backtesting engine integration tests
│
├── assets/                       # Static assets (fonts, images)
├── fonts/                        # Custom font files for PDF generation
├── notebooks/                    # Jupyter notebooks for exploratory analysis
├── data/                         # Cached or sample data files
└── requirements.txt              # Pinned dependency list
```

**Module responsibilities at a glance:**

- `data/` — all I/O with external data sources; the rest of the codebase consumes clean DataFrames
- `strategies/` — stateless signal generators; each module receives a DataFrame and returns it with a `Signal` column
- `engine/` — stateful simulation layer; consumes signal DataFrames and produces `BacktestResult` objects
- `analytics/` — pure mathematical functions; no I/O, no side effects
- `dashboard/` — Plotly figure factories and Streamlit rendering helpers
- `reports/` — PDF assembly; reads from `BacktestResult` and `perf` dict
- `utils/` — shared constants and formatting utilities with no domain logic

---

## ⚙️ System Workflow

```
┌─────────────┐    ┌─────────────┐    ┌───────────────────┐    ┌──────────────────┐
│  User Input │───▶│  Data Fetch │───▶│  Preprocessing    │───▶│ Signal Generation│
│  (Sidebar)  │    │  (yfinance) │    │  (preprocess.py)  │    │  (strategies/)   │
└─────────────┘    └─────────────┘    └───────────────────┘    └────────┬─────────┘
                                                                         │
                                                                         ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────────┐    ┌──────────────────┐
│  PDF Export  │◀───│  Visualise   │◀───│  Analytics       │◀───│  Backtesting     │
│  (fpdf2)     │    │  (Plotly)    │    │  (performance.py)│    │  (backtester.py) │
└──────────────┘    └──────────────┘    └──────────────────┘    └──────────────────┘
```

**1. Data Fetching** — `fetch_data.py` calls `yfinance.download()` with the selected ticker and date range, returning a raw OHLCV DataFrame. `get_ticker_info()` fetches the company name for the ticker header block.

**2. Preprocessing** — `preprocess.py` normalises the index to `DatetimeIndex`, forward-fills missing price bars, enforces correct dtypes, and drops any leading NaN rows produced by the warm-up period.

**3. Strategy Signal Generation** — The selected strategy module receives the cleaned DataFrame and appends a `Signal` column: `+1` (BUY), `-1` (SELL), or `0` (HOLD). `strategy_utils.remove_duplicate_signals()` ensures no repeated consecutive signals of the same direction.

**4. Backtesting** — `BacktestEngine.run()` iterates over the signal DataFrame, executes virtual trades at the daily close price, maintains a running equity curve, and records each completed round-trip (entry date/price → exit date/price → P&L) in a `trade_log` DataFrame. The result is returned as a `BacktestResult` dataclass.

**5. Analytics** — `compute_performance_summary()` passes the equity curve and trade log through the pure metric functions in `analytics/metrics.py`, assembling a flat `dict` of all KPIs consumed by the UI and PDF exporter.

**6. Visualisation** — `dashboard/charts.py` constructs Plotly figures from the signal DataFrame and equity curve. The main app applies a shared dark-terminal layout configuration and renders them inside tabbed containers.

**7. PDF Export** — `reports/pdf_exporter.py` uses FPDF2 to build a multi-page institutional report, embedding a Matplotlib equity curve rendered to an in-memory byte buffer, the performance summary table, and the trade log.

---

## 🧮 Mathematical Concepts

### Simple Daily Returns

The daily percentage change in portfolio value:

```
r_t = (P_t - P_{t-1}) / P_{t-1}
```

### Logarithmic Returns

Log returns are time-additive and used for volatility and Sharpe calculations:

```
r_t^log = ln(P_t / P_{t-1})
```

### Sharpe Ratio (Annualised)

Risk-adjusted return relative to a risk-free rate (assumed zero):

```
Sharpe = (mean(r) × 252) / (std(r) × √252)
       = mean(r) / std(r) × √252
```

Where `r` is the series of daily returns and `252` is the number of trading days per year.

### Maximum Drawdown

The largest peak-to-trough decline in portfolio value over the backtest period:

```
Drawdown_t   = (P_t - max(P_0 ... P_t)) / max(P_0 ... P_t)
Max Drawdown = min(Drawdown_t)  ∀t
```

Implemented via NumPy vectorisation: `rolling_max = np.maximum.accumulate(equity)`.

### Calmar Ratio

Annualised return relative to maximum drawdown magnitude — used to assess return per unit of tail risk:

```
Calmar = Annualised Return / |Max Drawdown|
```

### Annualised Return

Compound annual growth rate over the backtest period of `N` trading days:

```
Annualised Return = (Final Value / Initial Capital)^(252/N) - 1
```

### Compound Growth Projection (Recursive)

`BacktestEngine.compound_growth()` is implemented using recursion, where the base case is year 0:

```python
def compound_growth(principal, rate, years):
    if years == 0:
        return principal
    return compound_growth(principal * (1 + rate), rate, years - 1)
```

This is equivalent to: `FV = PV × (1 + r)^n`

### Kelly Criterion

The optimal fraction of capital to allocate per trade to maximise long-run growth:

```
Kelly % = Win Rate - (1 - Win Rate) / (Avg Win / Avg Loss)
```

### Trade Expectancy

Expected dollar P&L per trade, accounting for win probability and magnitude:

```
Expectancy = (Win Rate × Avg Win) - (Loss Rate × Avg Loss)
```

---

## 🚀 Installation Guide

### Prerequisites

- Python 3.10 or higher
- `pip` package manager

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/quant-core.git
cd quant-core
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

> **Note:** The `requirements.txt` specifies `fpdf2>=2.7.9`. Do **not** install the legacy `fpdf` v1 package — it is a different library with an incompatible API. If you encounter an import error, run `pip uninstall fpdf && pip install fpdf2`.

### 4. Launch the Dashboard

```bash
streamlit run app.py
```

The terminal will print a local URL (typically `http://localhost:8501`). Open it in your browser.

### 5. Run the Test Suite

```bash
pytest tests/ -v
```

---

## 🖥 Dashboard Features

### Control Panel (Sidebar)

| Control | Description |
|---|---|
| **Category** | Groups tickers by sector: Tech, Finance, Energy, Consumer, Healthcare, India, Crypto, Custom |
| **Ticker Symbol** | Dropdown of curated tickers per category, or free-text entry for Custom |
| **Start / End Date** | Date range for historical data (defaults to 3-year lookback) |
| **Strategy** | Selector for MA Crossover, RSI, or Random benchmark |
| **MA Windows** | Short and long SMA period sliders (shown only for MA strategy) |
| **RSI Parameters** | RSI lookback window, oversold threshold, overbought threshold (shown only for RSI strategy) |
| **Initial Capital** | Starting portfolio value in USD (min $1,000, max $10,000,000) |
| **Execute Backtest** | Triggers the full data → signal → backtest → analytics pipeline |

### Performance Overview

Four primary KPI cards rendered as a terminal grid:

- **Total Return** — percentage gain/loss, colour-coded green/red
- **Sharpe Ratio** — annualised risk-adjusted return (green ≥ 1.0)
- **Win Rate** — percentage of profitable trades with total trade count
- **Max Drawdown** — peak-to-trough loss (always red)

Four secondary metric cells below the grid:

- Final Portfolio Value, Annualised Return, Annualised Volatility, Calmar Ratio

### Strategy Analytics

Four advanced metric cards:

- **Profit Factor** — gross wins divided by gross losses (highlighted green if ≥ 1.5)
- **Avg Hold Time** — mean calendar days between entry and exit
- **Expectancy / Trade** — expected dollar P&L per trade placed
- **Kelly Criterion** — theoretically optimal capital allocation fraction

### Chart Tabs

| Tab | Chart | Library |
|---|---|---|
| **Price & Signals** | OHLCV candlestick with BUY ▲ / SELL ▼ markers overlaid | Plotly |
| **Equity Curve** | Portfolio value over time with dashed initial capital baseline | Plotly |
| **Monthly Returns** | Year × Month heatmap, green/red gradient by return magnitude | Plotly |

### Strategy Comparison

Runs all three strategies (MA, RSI, Random) simultaneously on the same ticker and date range using default parameters. Displays side-by-side cards with Total Return, Sharpe Ratio, Win Rate, and Max Drawdown. The best-performing strategy by Sharpe is highlighted with a teal accent border and a `★` prefix.

### Compound Growth Projection

Applies the backtested annualised return forward over 1, 2, 3, 5, 10, 15, and 20-year horizons using a recursive compound growth calculation. Rendered as a proportional horizontal bar chart with projected portfolio value and percentage gain labels.

### Execution Log

Complete trade-by-trade breakdown displayed in a styled Streamlit DataFrame, showing entry date, entry price, exit date, exit price, shares, and P&L for every completed round-trip. A header badge displays total trade count and win/loss split.

### PDF Report Export

Clicking **⬇ Export PDF Report** generates a downloadable institutional PDF containing the full performance summary, equity curve chart, and trade log. The file is named `{TICKER}_{DATE}_quant_report.pdf`.

---

## 🐍 Python Concepts Demonstrated

This project was designed to showcase a broad set of Python programming concepts in a unified, production-quality application.

### Object-Oriented Programming (OOP)
`BacktestEngine` is a class with `__init__` for state initialisation (initial capital), an instance method `run()` for simulation, and a static method `compound_growth()` for recursive projections. `BacktestResult` is a dataclass encapsulating the engine output.

```python
class BacktestEngine:
    def __init__(self, initial_capital: float = 100_000.0):
        self.initial_capital = initial_capital

    def run(self, df: pd.DataFrame) -> BacktestResult:
        ...

    @staticmethod
    def compound_growth(principal: float, rate: float, years: int) -> float:
        if years == 0:
            return principal
        return BacktestEngine.compound_growth(principal * (1 + rate), rate, years - 1)
```

### Recursion
`compound_growth()` is a recursive static method with a clear base case (`years == 0`) used to project portfolio value forward over multi-year horizons.

### Lambda Functions
Used in the strategy comparison panel to rank strategies by Sharpe Ratio:

```python
best_strategy = max(
    comparison_results.keys(),
    key=lambda s: comparison_results[s]["Sharpe Ratio"]
)
```

Also used extensively in `utils/formatting.py` for currency, percentage, and ratio formatters.

### List Comprehensions
Used throughout the codebase. Examples include generating random signals and building projection tuples:

```python
raw_signals = [
    random.choice([1, -1]) if random.random() < signal_probability else 0
    for _ in range(n)
]

projections: list[tuple] = [
    (yr, BacktestEngine.compound_growth(initial, ann_rate, yr))
    for yr in years_list
]
```

### Dictionary Comprehensions
Strategy comparison results are assembled using a dictionary comprehension over a list of `(name, signal_df)` tuples:

```python
comparison_results: dict = {
    name: compute_performance_summary(engine.run(sig_df))
    for name, sig_df in comparison_strategies
}
```

### NumPy Vectorisation
All financial calculations avoid Python-level loops in favour of NumPy array operations:

```python
# Vectorised MA crossover signal
above = (df["MA_Short"] > df["MA_Long"]).astype(int)
raw_signal = above.diff().fillna(0).astype(int)

# Vectorised drawdown
rolling_max = np.maximum.accumulate(equity.values)
drawdown = (equity.values - rolling_max) / rolling_max
```

### File Handling
`data/fetch_data.py` reads and writes local CSV cache files for OHLCV data. `reports/pdf_exporter.py` writes PDF bytes to an in-memory `io.BytesIO` buffer before serving them to the Streamlit download button — demonstrating file I/O without touching the filesystem.

### Type Hints and Dataclasses
All function signatures use Python type hints. `BacktestResult` is defined as a `@dataclass` for structured, immutable output.

### Sets, Tuples, and Collections
Strategy labels are defined as string constants. Ticker categories use dictionaries of lists. Projection data is stored as `list[tuple]`. Signal value validation uses set membership (`unique.issubset({-1, 0, 1})`).

---

## 🔭 Future Improvements

| Feature | Description |
|---|---|
| **Live WebSocket Data** | Replace `yfinance` batch fetch with a live WebSocket feed (e.g. Alpaca, Binance) for real-time signal monitoring |
| **Database Persistence** | Store backtest results and trade logs in a SQLite or PostgreSQL database for historical comparison and session replay |
| **Strategy Parameter Optimisation** | Grid search or Bayesian optimisation over MA window combinations and RSI thresholds to maximise Sharpe Ratio |
| **Portfolio-Level Backtesting** | Extend the engine to support multi-asset portfolios with configurable position sizing and correlation-aware risk management |
| **Walk-Forward Validation** | Implement out-of-sample testing via rolling train/test splits to assess strategy robustness and avoid overfitting |
| **Benchmark Comparison** | Overlay a passive buy-and-hold benchmark on the equity curve for direct alpha attribution |
| **Cloud Deployment** | Containerise with Docker and deploy to Streamlit Cloud or a cloud provider with environment-variable-based secrets management |
| **Alert System** | Email or Telegram notifications when a strategy generates a live signal on the current trading day |

---

## ⚠️ Disclaimer

> **QUANT_CORE is a research and educational tool only.** All backtested results are hypothetical and based on historical data. Past performance does not guarantee future results. This software does not constitute financial advice. Do not use this system to make real investment decisions.

---

## 📜 License

This project is licensed under the **MIT License**.

```
MIT License

Copyright (c) 2024 Aditya Kale, Mayur Kaithwas

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## 👤 Contributors

<table>
  <tr>
    <td align="center">
      <b>Aditya Kale</b><br/>
      Architecture · Backtesting Engine · Analytics · UI Design
    </td>
    <td align="center">
      <b>Mayur Kaithwas</b><br/>
      Strategy Modules · Data Pipeline · PDF Export · Testing
    </td>
  </tr>
</table>

---

<div align="center">

`QUANT_CORE TERMINAL` &nbsp;·&nbsp; `NOT FINANCIAL ADVICE` &nbsp;·&nbsp; `FOR RESEARCH ONLY`

`DATA: YAHOO FINANCE` &nbsp;·&nbsp; `ENGINE: v2.0.0`

</div>
