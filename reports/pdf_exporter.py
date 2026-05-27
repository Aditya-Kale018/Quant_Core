# reports/pdf_exporter.py
# ─────────────────────────────────────────────────────────────────────────────
# PDF report generation for QUANT_CORE Terminal
# Demonstrates:
#   - File handling (open, write, read, file modes)
#   - FPDF for institutional PDF reports
#   - Matplotlib for static chart export (PNG attachment)
#   - Recursive compound growth projection
# ─────────────────────────────────────────────────────────────────────────────

from __future__ import annotations

import os
import io
import json
import datetime
import tempfile
from typing import Optional

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# Safe import: fpdf2 package exposes `fpdf` as the module name.
# The legacy `fpdf` (v1) package is incompatible — fpdf2 must be installed.
# If fpdf2 is missing, attempt a one-time auto-install so the app recovers
# without requiring a full environment rebuild (e.g. Streamlit Cloud cold start).
try:
    from fpdf import FPDF
    # Verify this is fpdf2 (v2+), not the incompatible legacy fpdf v1.
    # fpdf2 exposes __version__ on the module; fpdf v1 does not.
    import fpdf as _fpdf_mod
    _ver = getattr(_fpdf_mod, "__version__", "1.0")
    _major = int(str(_ver).split(".")[0])
    if _major < 2:
        raise ImportError(f"fpdf v1 ({_ver}) is installed — fpdf2 (v2+) is required.")
except ImportError as _fpdf_import_err:
    import subprocess
    import sys
    try:
        # Uninstall legacy v1 if present, then install fpdf2
        subprocess.check_call(
            [sys.executable, "-m", "pip", "uninstall", "fpdf", "-y"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "fpdf2>=2.7.9", "--quiet"],
        )
        from fpdf import FPDF  # retry after install
    except Exception as _install_err:
        raise ImportError(
            "fpdf2 is not installed and auto-install failed.\n"
            "Fix manually by running in your terminal:\n"
            "  pip uninstall fpdf -y && pip install fpdf2\n"
            f"Auto-install error: {_install_err}\n"
            f"Original import error: {_fpdf_import_err}"
        ) from _install_err

# Ensure output directory exists at module load time (not just inside the function),
# so that any path-related errors surface early and clearly.
os.makedirs("reports/output", exist_ok=True)

from engine.backtester import BacktestEngine
from utils.constants    import DATA_SOURCE_META, DEFAULT_GROWTH_RATE, DEFAULT_GROWTH_YEARS
from utils.formatting   import fmt_currency, fmt_percent, fmt_ratio


# ── Colour palette ────────────────────────────────────────────────────────────
_DARK      = (10, 13, 20)       # #0A0D14
_PANEL     = (17, 21, 29)       # #11151D
_BORDER    = (31, 41, 55)       # #1F2937
_GREEN_INT = (0, 224, 164)      # #00E0A4
_RED_INT   = (255, 107, 107)    # #FF6B6B
_TEXT      = (234, 234, 234)    # #EAEAEA
_MUTED     = (148, 163, 184)    # #94A3B8

# FPDF colour helpers (0-255 tuples)
def _R(c): return c[0]
def _G(c): return c[1]
def _B(c): return c[2]

# ── Font path resolution ──────────────────────────────────────────────────────
# Resolve fonts/ directory relative to this file so the PDF works regardless
# of the working directory Streamlit is launched from.
_FONTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
_FONT_REGULAR = os.path.join(_FONTS_DIR, "DejaVuSans.ttf")
_FONT_BOLD    = os.path.join(_FONTS_DIR, "DejaVuSans-Bold.ttf")
_FONT_ITALIC  = os.path.join(_FONTS_DIR, "DejaVuSans-Oblique.ttf")

# Fallback system font paths if the bundled fonts/ directory is missing
_SYSTEM_FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
]

def _resolve_font(primary: str, fallbacks: list[str]) -> str | None:
    """Return the first existing font path, or None if none found."""
    if os.path.exists(primary):
        return primary
    for fb in fallbacks:
        if os.path.exists(fb):
            return fb
    return None

def _sanitize(text: str) -> str:
    """
    Sanitize a string for PDF output.
    Replaces known problematic Unicode characters with ASCII equivalents
    as a safety fallback, though DejaVu should handle them natively.
    """
    replacements = {
        "→": "->",
        "←": "<-",
        "↑": "^",
        "↓": "v",
        "∞": "inf",
        "≥": ">=",
        "≤": "<=",
        "≠": "!=",
        "•": "-",
        "★": "*",
        "◈": "#",
        "◉": "#",
        "◎": "#",
        "⊕": "+",
        "✦": "*",
        "\u00b7": "·",  # middle dot — safe in Latin-1
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    return text


def _generate_equity_png(equity: pd.Series, initial_capital: float) -> str:
    """
    Generate equity curve + drawdown PNG using Matplotlib.
    Demonstrates: Matplotlib static chart export, NumPy drawdown.
    Returns path to temp PNG file.
    """
    arr  = equity.values.astype(float)
    peak = np.maximum.accumulate(arr)
    dd   = (arr - peak) / peak * 100

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(10, 5),
        gridspec_kw={"height_ratios": [0.68, 0.32]},
        sharex=True, facecolor="#0A0D14",
    )

    # Equity curve
    ax1.set_facecolor("#0C1018")
    ax1.plot(equity.index, arr, color="#00E0A4", linewidth=1.4)
    ax1.fill_between(equity.index, arr, initial_capital,
                     where=(arr >= initial_capital),
                     alpha=0.12, color="#00E0A4")
    ax1.axhline(initial_capital, color="#4B5563", linewidth=0.7, linestyle="--")
    ax1.set_ylabel("Portfolio ($)", color="#94A3B8", fontsize=8)
    ax1.tick_params(colors="#4B5563", labelsize=7)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}K"))
    for spine in ax1.spines.values():
        spine.set_edgecolor("#1F2937")
    ax1.grid(color="#1F2937", linewidth=0.4, alpha=0.5)

    # Drawdown
    ax2.set_facecolor("#0C1018")
    ax2.fill_between(equity.index, dd, 0, alpha=0.5, color="#FF6B6B")
    ax2.plot(equity.index, dd, color="#FF6B6B", linewidth=0.8)
    ax2.set_ylabel("Drawdown (%)", color="#94A3B8", fontsize=8)
    ax2.tick_params(colors="#4B5563", labelsize=7)
    ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:.1f}%"))
    for spine in ax2.spines.values():
        spine.set_edgecolor("#1F2937")
    ax2.grid(color="#1F2937", linewidth=0.4, alpha=0.5)

    plt.tight_layout(pad=0.5)

    # File handling: write PNG to temp file
    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    fig.savefig(tmp.name, dpi=120, bbox_inches="tight", facecolor="#0A0D14")
    plt.close(fig)
    return tmp.name


def _save_analytics_json(perf: dict, params: dict, path: str) -> None:
    """
    File handling: save analytics summary as JSON.
    Demonstrates open(), write(), file modes.
    """
    payload = {
        "generated_at": datetime.datetime.now().isoformat(),
        "ticker":       params.get("ticker", "N/A"),
        "strategy":     params.get("strategy", "N/A"),
        "date_range":   f"{params.get('start', '')} to {params.get('end', '')}",
        "metrics":      {k: (v if not isinstance(v, float) or (v == v) else None)
                         for k, v in perf.items()},
    }
    with open(path, "w", encoding="utf-8") as f:   # file handling: write mode
        json.dump(payload, f, indent=2, default=str)


class QuantReport(FPDF):
    """
    Custom FPDF subclass for QUANT_CORE institutional PDF reports.
    Demonstrates: OOP inheritance, file handling.

    Uses DejaVuSans (TrueType, uni=True) for full Unicode support including:
      - Arrow symbols (-> rendered as ASCII for safety)
      - Currency symbols ($, %)
      - Analytics text with special characters
    """

    def __init__(self, ticker: str, strategy: str):
        super().__init__(orientation="P", unit="mm", format="A4")
        self.ticker   = ticker
        self.strategy = strategy
        self.set_auto_page_break(auto=True, margin=18)
        self.set_margins(18, 18, 18)
        self._fonts_loaded = False
        self._load_unicode_fonts()

    def _load_unicode_fonts(self) -> None:
        """
        Register DejaVuSans TrueType fonts with uni=True for Unicode support.
        Falls back gracefully to Courier if fonts are unavailable.
        """
        regular_path = _resolve_font(_FONT_REGULAR, _SYSTEM_FONT_PATHS)
        bold_path    = _resolve_font(_FONT_BOLD,    [p.replace("DejaVuSans.ttf", "DejaVuSans-Bold.ttf") for p in _SYSTEM_FONT_PATHS])
        italic_path  = _resolve_font(_FONT_ITALIC,  [p.replace("DejaVuSans.ttf", "DejaVuSans-Oblique.ttf") for p in _SYSTEM_FONT_PATHS])

        if regular_path:
            self.add_font("DejaVu", "",  regular_path, uni=True)
            self._fonts_loaded = True
        if bold_path and self._fonts_loaded:
            self.add_font("DejaVu", "B", bold_path, uni=True)
        if italic_path and self._fonts_loaded:
            self.add_font("DejaVu", "I", italic_path, uni=True)

    def _font(self, style: str = "", size: int = 9) -> None:
        """Set font — DejaVu if loaded, otherwise Courier fallback."""
        if self._fonts_loaded:
            self.set_font("DejaVu", style, size)
        else:
            self.set_font("Courier", style, size)

    def _cell_safe(self, w, h, txt, **kwargs):
        """cell() wrapper that sanitizes text when DejaVu is unavailable."""
        if not self._fonts_loaded:
            txt = _sanitize(str(txt))
        self.cell(w, h, str(txt), **kwargs)

    def header(self):
        # Dark header bar
        self.set_fill_color(*_DARK)
        self.rect(0, 0, 210, 22, "F")
        self._font("B", 9)
        self.set_text_color(*_GREEN_INT)
        self.set_xy(8, 7)
        self.cell(0, 8, "QUANT_CORE  TERMINAL", ln=False)
        self.set_text_color(*_MUTED)
        self._font("", 7)
        self.set_xy(-70, 7)
        self.cell(60, 8, f"GENERATED  {datetime.date.today().isoformat()}", align="R")
        self.ln(14)

    def footer(self):
        self.set_y(-13)
        self.set_fill_color(*_DARK)
        self.rect(0, 284, 210, 13, "F")
        self._font("", 6)
        self.set_text_color(31, 41, 55)
        provider = DATA_SOURCE_META.get("provider", "YAHOO FINANCE").upper()
        self.cell(0, 8, f"NOT FINANCIAL ADVICE  |  RESEARCH ONLY  |  DATA: {provider}  |  PAGE {self.page_no()}", align="C")

    # ── Helpers ───────────────────────────────────────────────────────────
    def section_title(self, text: str) -> None:
        self.set_fill_color(*_PANEL)
        self.set_draw_color(*_BORDER)
        self._font("B", 8)
        self.set_text_color(*_GREEN_INT)
        self.rect(self.get_x(), self.get_y(), 174, 7, "DF")
        self.cell(174, 7, f"  {text.upper()}", ln=True)
        self.ln(2)

    def kv_row(self, label: str, value: str, positive: bool | None = None) -> None:
        self._font("", 8)
        self.set_text_color(*_MUTED)
        self.cell(70, 6, str(label))
        if positive is True:
            self.set_text_color(*_GREEN_INT)
        elif positive is False:
            self.set_text_color(*_RED_INT)
        else:
            self.set_text_color(*_TEXT)
        self._font("B", 8)
        self.cell(0, 6, str(value), ln=True)
        self.set_text_color(*_TEXT)


def generate_pdf_report(
    perf:    dict,
    params:  dict,
    trade_log: pd.DataFrame,
    equity:  pd.Series,
    ticker_info: dict,
) -> bytes:
    """
    Generate a full institutional PDF report.

    Demonstrates:
    - File handling: open/write/read with multiple modes
    - Matplotlib chart export to PNG
    - FPDF report generation with Unicode font support
    - Recursive compound growth projection
    - Dictionary, list, tuple usage

    Returns raw PDF bytes.
    """
    # Ensure output directory exists (also created at module load, but guard here too
    # in case the working directory changed between import time and call time).
    os.makedirs("reports/output", exist_ok=True)

    # ── 1. Save analytics JSON (file handling: write mode) ───────────────
    json_path = f"reports/output/{params.get('ticker','UNKNOWN')}_analytics.json"
    _save_analytics_json(perf, params, json_path)

    # ── 2. Save trade log CSV (file handling: write mode) ─────────────────
    csv_path = f"reports/output/{params.get('ticker','UNKNOWN')}_trades.csv"
    if not trade_log.empty:
        trade_log.to_csv(csv_path, index=False)

    # ── 3. Generate chart PNG (Matplotlib) ────────────────────────────────
    chart_path = None
    if not equity.empty:
        chart_path = _generate_equity_png(equity, perf["Initial Capital ($)"])

    # ── 4. Build PDF ──────────────────────────────────────────────────────
    ticker   = params.get("ticker", "N/A")
    strategy = params.get("strategy", "N/A")

    pdf = QuantReport(ticker=ticker, strategy=strategy)
    pdf.add_page()

    # ── Cover block ───────────────────────────────────────────────────────
    pdf.set_fill_color(*_PANEL)
    pdf.rect(18, 30, 174, 28, "F")
    pdf.set_xy(22, 34)
    pdf._font("B", 18)
    pdf.set_text_color(*_TEXT)
    pdf.cell(0, 10, ticker, ln=True)
    pdf.set_x(22)
    pdf._font("", 9)
    pdf.set_text_color(*_MUTED)
    pdf.cell(0, 6, f"{ticker_info.get('name', ticker)}  |  {strategy}", ln=True)
    pdf.set_x(22)
    pdf._font("", 8)
    date_range = f"{params.get('start','')} to {params.get('end','')}  |  Capital: {fmt_currency(perf['Initial Capital ($)'])}"
    pdf.cell(0, 6, date_range, ln=True)
    pdf.ln(14)

    # ── Performance summary ───────────────────────────────────────────────
    pdf.section_title("Performance Summary")

    tot_ret  = perf["Total Return"]
    ann_ret  = perf["Annualised Return"]
    sharpe   = perf["Sharpe Ratio"]
    max_dd   = perf["Max Drawdown"]

    pdf.kv_row("Total Return",       fmt_percent(tot_ret),    positive=tot_ret >= 0)
    pdf.kv_row("Annualised Return",  fmt_percent(ann_ret),    positive=ann_ret >= 0)
    pdf.kv_row("Final Portfolio",    fmt_currency(perf["Final Portfolio ($)"]))
    pdf.kv_row("Sharpe Ratio",       fmt_ratio(sharpe, 3),    positive=sharpe >= 1)
    pdf.kv_row("Max Drawdown",       fmt_percent(max_dd),     positive=False)
    pdf.kv_row("Volatility",         fmt_percent(perf["Volatility"]))
    pdf.kv_row("Calmar Ratio",       fmt_ratio(perf["Calmar Ratio"], 2))
    pdf.kv_row("Total Trades",       str(perf["Total Trades"]))
    pdf.kv_row("Win Rate",           fmt_percent(perf["Win Rate"]))
    pdf.kv_row("Avg Win/Loss Ratio", fmt_ratio(perf["Avg Win/Loss"], 2))
    pdf.ln(4)

    # ── Advanced analytics ────────────────────────────────────────────────
    pdf.section_title("Advanced Analytics")

    if not trade_log.empty:
        wins   = trade_log.loc[trade_log["P&L ($)"] > 0, "P&L ($)"].sum()
        losses = trade_log.loc[trade_log["P&L ($)"] <= 0, "P&L ($)"].abs().sum()
        pf     = wins / losses if losses > 0 else float("inf")

        wr         = perf["Win Rate"]
        avg_win    = trade_log.loc[trade_log["P&L ($)"] > 0,  "P&L ($)"].mean() if wins  > 0 else 0
        avg_loss   = trade_log.loc[trade_log["P&L ($)"] <= 0, "P&L ($)"].abs().mean() if losses > 0 else 0
        expectancy = wr * avg_win - (1 - wr) * avg_loss
        wl         = perf["Avg Win/Loss"]
        kelly      = wr - (1 - wr) / wl if wl > 0 else 0.0

        pf_str = f"{pf:.2f}" if pf != float("inf") else "inf"
        pdf.kv_row("Profit Factor",    pf_str,                          positive=pf >= 1.5)
        pdf.kv_row("Expectancy/Trade", fmt_currency(expectancy),        positive=expectancy >= 0)
        pdf.kv_row("Kelly Criterion",  f"{kelly*100:.1f}%",             positive=kelly >= 0)

        try:
            entries  = pd.to_datetime(trade_log["Entry Date"])
            exits    = pd.to_datetime(trade_log["Exit Date"])
            avg_hold = int(round((exits - entries).dt.days.mean()))
            pdf.kv_row("Avg Hold Time", f"{avg_hold} days")
        except Exception:
            pass
    pdf.ln(4)

    # ── Compound growth projection (recursive) ────────────────────────────
    pdf.section_title("Compound Growth Projection (Recursive)")
    initial = perf["Initial Capital ($)"]
    ann_r   = perf["Annualised Return"]

    # List comprehension: generate projection table entries
    projections: list[tuple] = [
        (yr, BacktestEngine.compound_growth(initial, ann_r, yr))
        for yr in [1, 2, 3, 5, 10]
    ]

    pdf._font("B", 7)
    pdf.set_text_color(*_MUTED)
    # Tuple unpacking in loop
    for yr, projected in projections:
        gain = projected - initial
        gain_str = fmt_currency(gain)
        label = f"Year {yr:>2}  ({ann_r*100:.1f}% p.a.)"
        value = f"{fmt_currency(projected)}  (Gain: {gain_str})"
        pdf.kv_row(label, value, positive=gain >= 0)
    pdf.ln(4)

    # ── Trade history (sample — top 15) ───────────────────────────────────
    if not trade_log.empty:
        sample_count = min(15, len(trade_log))
        pdf.section_title(f"Trade History (Latest {sample_count} Trades)")
        sample = trade_log.tail(sample_count)

        # Header row
        pdf.set_fill_color(*_BORDER)
        pdf._font("B", 6.5)
        pdf.set_text_color(*_MUTED)
        for hdr, w in [("ENTRY",20),("EXIT",20),("BUY@",22),("SELL@",22),("P&L($)",24),("RETURN",20),("TYPE",18)]:
            pdf.cell(w, 5.5, hdr, fill=True, border=0)
        pdf.ln()

        # Rows — list comprehension for positive/negative styling
        for i, (_, row) in enumerate(sample.iterrows()):
            pnl  = float(row["P&L ($)"])
            fill = (i % 2 == 0)
            pdf.set_fill_color(*(14, 18, 25) if fill else _PANEL)
            pdf._font("", 6.5)
            pdf.set_text_color(*_TEXT)
            pdf.cell(20, 5, str(row["Entry Date"])[:10], fill=fill)
            pdf.cell(20, 5, str(row["Exit Date"])[:10],  fill=fill)
            pdf.cell(22, 5, f"${row['Entry Price']:,.2f}", fill=fill)
            pdf.cell(22, 5, f"${row['Exit Price']:,.2f}",  fill=fill)
            clr = _GREEN_INT if pnl >= 0 else _RED_INT
            pdf.set_text_color(*clr)
            pnl_str = f"+${pnl:,.2f}" if pnl >= 0 else f"-${abs(pnl):,.2f}"
            pdf.cell(24, 5, pnl_str, fill=fill)
            pct = float(row["P&L (%)"])
            pct_str = f"+{pct:.2f}%" if pct >= 0 else f"{pct:.2f}%"
            pdf.cell(20, 5, pct_str, fill=fill)
            pdf.set_text_color(*_MUTED)
            pdf.cell(18, 5, str(row["Type"]), fill=fill)
            pdf.ln()
        pdf.ln(4)

    # ── Equity chart ──────────────────────────────────────────────────────
    if chart_path and os.path.exists(chart_path):
        pdf.add_page()
        pdf.section_title("Equity Curve & Drawdown")
        pdf.image(chart_path, x=18, y=None, w=174)
        # Clean up temp file
        try:
            os.unlink(chart_path)
        except Exception:
            pass
        pdf.ln(4)

    # ── Footer note ───────────────────────────────────────────────────────
    pdf._font("", 7)
    pdf.set_text_color(31, 41, 55)
    pdf.cell(0, 6, "Report generated by QUANT_CORE Terminal  |  Not financial advice  |  For research and educational purposes only.", ln=True)

    # ── Output PDF bytes using file-like object ────────────────────────────
    # fpdf2's output() returns a bytearray; convert explicitly to bytes for
    # Streamlit's st.download_button (requires bytes or BytesIO).
    pdf_bytes = bytes(pdf.output())

    # Also save to disk (file handling: binary write mode)
    save_path = f"reports/output/{ticker}_{datetime.date.today().isoformat()}_report.pdf"
    try:
        with open(save_path, "wb") as f:   # file handling: 'wb' binary write
            f.write(pdf_bytes)
    except OSError:
        # Non-fatal: disk save failure should not prevent the in-memory download
        pass

    # Validate we have real PDF bytes before returning
    if not pdf_bytes or len(pdf_bytes) < 4:
        raise RuntimeError("PDF generation produced empty output. Check fpdf2 installation.")

    return pdf_bytes