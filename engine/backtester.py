# engine/backtester.py
# ─────────────────────────────────────────────────────────────────────────────
# Core backtesting engine
# Demonstrates: classes, dataclasses, NumPy, list comprehensions, lambda
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import numpy as np
import pandas as pd
from dataclasses import dataclass, field


@dataclass
class BacktestResult:
    """
    Container for backtest output.
    Demonstrates dataclass usage.

    Fields:
        equity_curve : pd.Series  — portfolio value over time
        trade_log    : pd.DataFrame — individual trade records
        initial_capital : float
    """
    equity_curve:    pd.Series
    trade_log:       pd.DataFrame
    initial_capital: float
    final_value:     float = field(init=False)

    def __post_init__(self):
        self.final_value = (
            float(self.equity_curve.iloc[-1])
            if not self.equity_curve.empty
            else self.initial_capital
        )


class BacktestEngine:
    """
    Event-driven backtesting engine.
    Simulates a fully-invested long-only strategy (one position at a time).

    Demonstrates:
    - OOP with __init__, methods
    - NumPy arrays for vectorised drawdown
    - List comprehensions for trade filtering
    - Lambda for sorting trade records
    """

    def __init__(self, initial_capital: float = 100_000.0) -> None:
        self.initial_capital = initial_capital

    # ── Recursive compound growth calculator ──────────────────────────────
    @staticmethod
    def compound_growth(capital: float, rate: float, years: int) -> float:
        """
        Recursive compound growth calculator.
        Demonstrates: recursion

        Args:
            capital : starting value
            rate    : annual growth rate (e.g. 0.10 for 10%)
            years   : number of years

        Returns:
            projected portfolio value
        """
        if years <= 0:
            return capital
        return BacktestEngine.compound_growth(capital * (1 + rate), rate, years - 1)

    def run(self, signal_df: pd.DataFrame) -> BacktestResult:
        """
        Simulate trading over *signal_df*.

        Signal column: +1 = BUY, -1 = SELL, 0 = HOLD
        Fully-invested: on BUY → buy as many whole shares as cash allows
        On SELL → liquidate entire position

        Returns BacktestResult.
        """
        df = signal_df.copy().reset_index()
        if "Date" not in df.columns:
            df = df.rename(columns={df.columns[0]: "Date"})

        cash       = self.initial_capital
        shares     = 0.0
        in_trade   = False
        entry_price = 0.0
        entry_date  = None

        # Lists to build equity curve and trade log
        equity_values: list[float] = []
        trades:        list[dict]  = []

        for _, row in df.iterrows():
            price  = float(row["Close"])
            signal = int(row.get("Signal", 0))
            date   = row["Date"]

            # BUY signal
            if signal == 1 and not in_trade and cash > 0:
                shares      = cash / price
                cash        = 0.0
                in_trade    = True
                entry_price = price
                entry_date  = date

            # SELL signal
            elif signal == -1 and in_trade and shares > 0:
                proceeds    = shares * price
                pnl         = proceeds - (shares * entry_price)
                pnl_pct     = pnl / (shares * entry_price)
                cash        = proceeds
                # Trade record as dictionary
                trades.append({
                    "Entry Date":  str(entry_date)[:10],
                    "Exit Date":   str(date)[:10],
                    "Entry Price": round(entry_price, 4),
                    "Exit Price":  round(price, 4),
                    "Shares":      round(shares, 4),
                    "P&L ($)":     round(pnl, 2),
                    "P&L (%)":     round(pnl_pct * 100, 2),
                    "Type":        "LONG",
                })
                shares   = 0.0
                in_trade = False

            # Portfolio value
            portfolio_value = cash + shares * price
            equity_values.append(portfolio_value)

        # Build equity curve as Series
        equity_curve = pd.Series(
            equity_values,
            index=pd.to_datetime(df["Date"].values),
            name="Portfolio",
        )

        # Build trade log DataFrame — use lambda to sort by date
        if trades:
            trade_log = pd.DataFrame(trades)
            # Lambda sort by entry date
            trade_log = trade_log.sort_values(
                by="Entry Date",
                key=lambda col: pd.to_datetime(col),
            ).reset_index(drop=True)
        else:
            trade_log = pd.DataFrame(
                columns=["Entry Date", "Exit Date", "Entry Price",
                         "Exit Price", "Shares", "P&L ($)", "P&L (%)", "Type"]
            )

        return BacktestResult(
            equity_curve=equity_curve,
            trade_log=trade_log,
            initial_capital=self.initial_capital,
        )
