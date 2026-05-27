# dashboard/charts.py
# ─────────────────────────────────────────────────────────────────────────────
# Plotly chart builders for QUANT_CORE Terminal
# Demonstrates: Plotly, NumPy, pandas
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


_BG       = "#0C1018"
_PANEL    = "#11151D"
_BORDER   = "#1F2937"
_GREEN    = "#00E0A4"
_RED      = "#FF6B6B"
_MUTED    = "#4B5563"
_TEXT     = "#EAEAEA"
_MONO     = "IBM Plex Mono"

# ── rgba helpers (Plotly requires rgba() for transparent colors) ──────────────
_GREEN_33  = "rgba(0,224,164,0.333)"   # _GREEN + "55"
_GREEN_53  = "rgba(0,224,164,0.533)"   # _GREEN + "88"
_GREEN_09  = "rgba(0,224,164,0.094)"   # _GREEN + "18"
_RED_33    = "rgba(255,107,107,0.333)" # _RED   + "55"
_RED_53    = "rgba(255,107,107,0.533)" # _RED   + "88"
_RED_19    = "rgba(255,107,107,0.188)" # _RED   + "30"
_MUTED_33  = "rgba(75,85,99,0.333)"   # _MUTED + "55"
_BORDER_27 = "rgba(31,41,55,0.267)"   # _BORDER + "44"


def candlestick_chart(
    df: pd.DataFrame,
    ticker: str = "",
    strategy_name: str = "",
) -> go.Figure:
    """
    Large candlestick chart with buy/sell signal markers and volume bars.
    """
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.78, 0.22],
        vertical_spacing=0.02,
    )

    # Candlestick
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["Open"],
        high=df["High"],
        low=df["Low"],
        close=df["Close"],
        increasing_line_color=_GREEN,
        decreasing_line_color=_RED,
        increasing_fillcolor=_GREEN_33,
        decreasing_fillcolor=_RED_33,
        line_width=1,
        name="OHLC",
        showlegend=False,
    ), row=1, col=1)

    # MA lines if present
    if "MA_Short" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MA_Short"],
            line=dict(color="#60A5FA", width=1.2, dash="solid"),
            name=f"MA Short",
            showlegend=True,
        ), row=1, col=1)
    if "MA_Long" in df.columns:
        fig.add_trace(go.Scatter(
            x=df.index, y=df["MA_Long"],
            line=dict(color="#FBBF24", width=1.2, dash="solid"),
            name=f"MA Long",
            showlegend=True,
        ), row=1, col=1)

    # RSI overlay on price area if present
    if "RSI" in df.columns:
        # Draw RSI in a separate band annotation
        pass

    # Buy/Sell markers
    buy_dates  = df.index[df["Signal"] == 1]
    sell_dates = df.index[df["Signal"] == -1]

    if len(buy_dates) > 0:
        fig.add_trace(go.Scatter(
            x=buy_dates,
            y=df.loc[buy_dates, "Low"] * 0.99,
            mode="markers",
            marker=dict(symbol="triangle-up", size=9, color=_GREEN, line=dict(width=1, color="#0A0D14")),
            name="BUY",
            showlegend=True,
        ), row=1, col=1)

    if len(sell_dates) > 0:
        fig.add_trace(go.Scatter(
            x=sell_dates,
            y=df.loc[sell_dates, "High"] * 1.01,
            mode="markers",
            marker=dict(symbol="triangle-down", size=9, color=_RED, line=dict(width=1, color="#0A0D14")),
            name="SELL",
            showlegend=True,
        ), row=1, col=1)

    # Volume bars
    if "Volume" in df.columns:
        colors = [_GREEN_53 if c >= o else _RED_53
                  for c, o in zip(df["Close"].values, df["Open"].values)]
        fig.add_trace(go.Bar(
            x=df.index,
            y=df["Volume"],
            marker_color=colors,
            name="Volume",
            showlegend=False,
        ), row=2, col=1)

    _apply_terminal_layout(fig, f"{ticker}  ·  {strategy_name}" if ticker else "Price & Signals")

    fig.update_xaxes(rangeslider_visible=False)
    fig.update_yaxes(
        row=1, tickfont=dict(family=_MONO, size=10, color=_MUTED),
        gridcolor=_BORDER_27, zeroline=False,
    )
    fig.update_yaxes(
        row=2, tickfont=dict(family=_MONO, size=9, color=_MUTED),
        gridcolor=_BORDER_27, zeroline=False,
    )

    # Legend
    fig.update_layout(
        legend=dict(
            orientation="h", x=0, y=1.02,
            bgcolor="rgba(0,0,0,0)",
            font=dict(family=_MONO, size=10, color=_MUTED),
        )
    )

    return fig


def equity_curve_chart(
    equity: pd.Series,
    initial_capital: float,
    ticker: str = "",
) -> go.Figure:
    """
    Equity curve with drawdown fill.
    Demonstrates NumPy for drawdown computation.
    """
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        row_heights=[0.68, 0.32],
        vertical_spacing=0.04,
    )

    # Equity curve
    arr     = equity.values.astype(float)
    pct_ret = (arr - initial_capital) / initial_capital * 100

    fig.add_trace(go.Scatter(
        x=equity.index, y=arr,
        fill="tozeroy",
        fillcolor=_GREEN_09,
        line=dict(color=_GREEN, width=1.5),
        name="Portfolio Value",
    ), row=1, col=1)

    # Initial capital line
    fig.add_hline(
        y=initial_capital, line_dash="dash",
        line_color=_MUTED_33, line_width=1,
        row=1, col=1,
    )

    # Drawdown (NumPy)
    peak = np.maximum.accumulate(arr)
    dd   = (arr - peak) / peak * 100

    fig.add_trace(go.Scatter(
        x=equity.index, y=dd,
        fill="tozeroy",
        fillcolor=_RED_19,
        line=dict(color=_RED, width=1),
        name="Drawdown (%)",
    ), row=2, col=1)

    _apply_terminal_layout(fig, f"Equity Curve  ·  {ticker}" if ticker else "Equity Curve")
    fig.update_yaxes(row=1, tickprefix="$", tickfont=dict(family=_MONO, size=10, color=_MUTED), gridcolor=_BORDER_27)
    fig.update_yaxes(row=2, ticksuffix="%", tickfont=dict(family=_MONO, size=10, color=_MUTED), gridcolor=_BORDER_27)

    return fig


def monthly_returns_heatmap(equity: pd.Series) -> go.Figure:
    """
    Monthly returns heatmap.
    """
    monthly = equity.resample("ME").last().pct_change().dropna()
    if monthly.empty:
        fig = go.Figure()
        _apply_terminal_layout(fig, "Monthly Returns")
        return fig

    monthly.index = pd.to_datetime(monthly.index)
    years  = sorted(monthly.index.year.unique())
    months = list(range(1, 13))
    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    z = []
    for yr in years:
        row = []
        for mo in months:
            mask = (monthly.index.year == yr) & (monthly.index.month == mo)
            val  = monthly[mask].values
            row.append(float(val[0] * 100) if len(val) > 0 else None)
        z.append(row)

    fig = go.Figure(data=go.Heatmap(
        z=z,
        x=month_labels,
        y=[str(y) for y in years],
        colorscale=[[0, _RED], [0.5, "#1F2937"], [1, _GREEN]],
        zmid=0,
        text=[[f"{v:.1f}%" if v is not None else "" for v in row] for row in z],
        texttemplate="%{text}",
        textfont=dict(family=_MONO, size=9, color=_TEXT),
        colorbar=dict(
            tickfont=dict(family=_MONO, size=9, color=_MUTED),
            outlinewidth=0,
            thickness=12,
        ),
        hoverongaps=False,
    ))

    _apply_terminal_layout(fig, "Monthly Returns (%)")
    fig.update_layout(height=300)

    return fig


def _apply_terminal_layout(fig: go.Figure, title: str = "") -> None:
    """Apply QUANT_CORE terminal dark theme to any figure."""
    fig.update_layout(
        paper_bgcolor=_BG,
        plot_bgcolor=_BG,
        font=dict(family=_MONO, color=_MUTED),
        title=dict(
            text=title,
            font=dict(family=_MONO, size=11, color=_MUTED),
            x=0.01,
        ),
        margin=dict(l=55, r=20, t=40, b=40),
        xaxis=dict(
            showgrid=False,
            tickfont=dict(family=_MONO, size=10, color=_MUTED),
            linecolor=_BORDER,
            zeroline=False,
        ),
        yaxis=dict(
            gridcolor=_BORDER_27,
            tickfont=dict(family=_MONO, size=10, color=_MUTED),
            linecolor=_BORDER,
            zeroline=False,
        ),
    )
