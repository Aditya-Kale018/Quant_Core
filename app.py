# app.py
# ─────────────────────────────────────────────────────────────────────────────
# QUANT_CORE Terminal v2.0 — Professional Quant Backtesting Dashboard
# Run with:  streamlit run app.py
#
# Demonstrates:
#   - File Handling        : fetch_data.py, pdf_exporter.py
#   - PDF Generation       : reports/pdf_exporter.py (FPDF + Matplotlib)
#   - Random Module        : strategies/random_strategy.py
#   - Lists/Dicts/Sets/Tuples: utils/constants.py, analytics/performance.py
#   - List Comprehensions  : throughout analytics and formatting
#   - Lambda Functions     : sorting, formatting in multiple modules
#   - Recursion            : BacktestEngine.compound_growth()
#   - NumPy                : vectorised returns, drawdown, volatility
#   - Matplotlib           : static chart export embedded in PDF
# ─────────────────────────────────────────────────────────────────────────────

import streamlit as st

# ── Page config (must be the very first Streamlit call) ──────────────────────
st.set_page_config(
    page_title="QUANT_CORE Terminal",
    page_icon="⬡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Professional Quant Terminal CSS ──────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Fonts: IBM Plex Mono + IBM Plex Sans ── */
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

*, *::before, *::after { box-sizing: border-box; }

html, body, .stApp {
    background-color: #0A0D14 !important;
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #EAEAEA !important;
}

#MainMenu, footer, header { visibility: hidden; }
.stDeployButton { display: none; }
[data-testid="stToolbar"] { display: none; }

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: #0A0D14; }
::-webkit-scrollbar-thumb { background: #1F2937; border-radius: 2px; }
::-webkit-scrollbar-thumb:hover { background: #00E0A4; }

.main .block-container { padding: 0 !important; max-width: 100% !important; }

/* ══ TOP BAR ═══════════════════════════════════════════════════════════════ */
.qc-topbar {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0.75rem 2rem; background: #0C1018;
    border-bottom: 1px solid #1F2937; position: sticky; top: 0; z-index: 100;
}
.qc-topbar-brand { display: flex; align-items: center; gap: 10px; }
.qc-topbar-logo {
    width: 28px; height: 28px; background: #00E0A4;
    clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%);
}
.qc-topbar-name { font-family: 'IBM Plex Mono', monospace; font-size: 0.85rem; font-weight: 600; letter-spacing: 0.2em; color: #EAEAEA; }
.qc-topbar-name span { color: #00E0A4; }
.qc-topbar-meta { font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; color: #4B5563; letter-spacing: 0.05em; }
.qc-status-dot { display: inline-block; width: 6px; height: 6px; background: #00E0A4; border-radius: 50%; margin-right: 6px; animation: pulse 2s infinite; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.3; } }

/* ══ CONTENT ════════════════════════════════════════════════════════════════ */
.qc-content { padding: 1.5rem 2rem; }

/* ══ SECTION HEADERS ════════════════════════════════════════════════════════ */
.qc-section-header { display: flex; align-items: center; gap: 10px; margin: 1.8rem 0 1rem 0; }
.qc-section-line { flex: 1; height: 1px; background: #1F2937; }
.qc-section-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.62rem; font-weight: 600; letter-spacing: 0.18em; color: #4B5563; text-transform: uppercase; white-space: nowrap; }
.qc-section-label span { color: #00E0A4; margin-right: 4px; }

/* ══ KPI CARDS ══════════════════════════════════════════════════════════════ */
.qc-kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1px; background: #1F2937; border: 1px solid #1F2937; border-radius: 6px; overflow: hidden; }
.qc-kpi-card { background: #11151D; padding: 1.1rem 1.4rem; position: relative; transition: background 0.15s; }
.qc-kpi-card:hover { background: #141922; }
.qc-kpi-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 2px; background: transparent; transition: background 0.15s; }
.qc-kpi-card:hover::before { background: #00E0A4; }
.qc-kpi-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; font-weight: 500; letter-spacing: 0.14em; color: #4B5563; text-transform: uppercase; margin-bottom: 0.5rem; }
.qc-kpi-value { font-family: 'IBM Plex Mono', monospace; font-size: 1.55rem; font-weight: 600; color: #EAEAEA; line-height: 1; margin-bottom: 0.35rem; }
.qc-kpi-value.positive { color: #00E0A4; }
.qc-kpi-value.negative { color: #F87171; }
.qc-kpi-sub { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #374151; letter-spacing: 0.05em; }

/* ══ SECONDARY METRICS ══════════════════════════════════════════════════════ */
.qc-metric-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 8px; }
.qc-metric-mini { background: #0E1219; border: 1px solid #1F2937; border-radius: 4px; padding: 0.7rem 1rem; display: flex; justify-content: space-between; align-items: center; }
.qc-metric-mini-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.58rem; color: #4B5563; letter-spacing: 0.1em; text-transform: uppercase; }
.qc-metric-mini-value { font-family: 'IBM Plex Mono', monospace; font-size: 0.82rem; font-weight: 500; color: #9CA3AF; }

/* ══ STRATEGY METRICS ═══════════════════════════════════════════════════════ */
.qc-strat-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; }
.qc-strat-card { background: #0E1219; border: 1px solid #1F2937; border-radius: 4px; padding: 0.85rem 1rem; border-left: 2px solid rgba(0,224,164,0.19); }
.qc-strat-card-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.57rem; color: #4B5563; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 0.4rem; }
.qc-strat-card-value { font-family: 'IBM Plex Mono', monospace; font-size: 1.05rem; font-weight: 500; color: #D1D5DB; }
.qc-strat-card-value.accent { color: #00E0A4; }

/* ══ CHART CONTAINER ════════════════════════════════════════════════════════ */
.qc-chart-container { background: #0C1018; border: 1px solid #1F2937; border-radius: 6px; padding: 1px; overflow: hidden; }
[data-testid="stPlotlyChart"] { background: #0C1018 !important; border: 1px solid #1F2937 !important; border-radius: 6px !important; overflow: hidden !important; padding: 1px !important; }

/* ══ TABS ════════════════════════════════════════════════════════════════════ */
.stTabs [data-baseweb="tab-list"] { background: transparent !important; border-bottom: 1px solid #1F2937 !important; gap: 0 !important; padding: 0 !important; }
.stTabs [data-baseweb="tab"] { background: transparent !important; border: none !important; border-bottom: 2px solid transparent !important; color: #4B5563 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.68rem !important; font-weight: 500 !important; letter-spacing: 0.1em !important; text-transform: uppercase !important; padding: 0.65rem 1.4rem !important; border-radius: 0 !important; transition: all 0.15s !important; }
.stTabs [data-baseweb="tab"]:hover { color: #9CA3AF !important; background: #0E1219 !important; }
.stTabs [aria-selected="true"] { color: #00E0A4 !important; border-bottom: 2px solid #00E0A4 !important; background: transparent !important; }
.stTabs [data-baseweb="tab-panel"] { padding: 1.2rem 0 0 0 !important; background: transparent !important; }

/* ══ TRADE TABLE ═════════════════════════════════════════════════════════════ */
.qc-table-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.75rem; }
.qc-table-title { font-family: 'IBM Plex Mono', monospace; font-size: 0.62rem; font-weight: 600; letter-spacing: 0.18em; color: #4B5563; text-transform: uppercase; }
.qc-table-badge { font-family: 'IBM Plex Mono', monospace; font-size: 0.58rem; background: #11151D; border: 1px solid #1F2937; border-radius: 3px; padding: 2px 8px; color: #6B7280; letter-spacing: 0.08em; }
.stDataFrame { border: 1px solid #1F2937 !important; border-radius: 4px !important; overflow: hidden !important; }

/* ══ TICKER BLOCK ═══════════════════════════════════════════════════════════ */
.qc-ticker-block { background: #0C1018; border: 1px solid #1F2937; border-radius: 6px; padding: 1rem 1.5rem; display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.2rem; }
.qc-ticker-symbol { font-family: 'IBM Plex Mono', monospace; font-size: 1.4rem; font-weight: 600; color: #EAEAEA; letter-spacing: 0.05em; }
.qc-ticker-name { font-family: 'IBM Plex Sans', sans-serif; font-size: 0.78rem; color: #4B5563; margin-top: 2px; }
.qc-ticker-strategy { font-family: 'IBM Plex Mono', monospace; font-size: 0.68rem; color: #00E0A4; background: rgba(0,224,164,0.03); border: 1px solid rgba(0,224,164,0.15); border-radius: 3px; padding: 4px 10px; letter-spacing: 0.1em; text-transform: uppercase; }
.qc-ticker-range { font-family: 'IBM Plex Mono', monospace; font-size: 0.65rem; color: #374151; letter-spacing: 0.05em; text-align: right; }

/* ══ COMPARISON TABLE ═══════════════════════════════════════════════════════ */
.qc-compare-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.qc-compare-card { background: #0E1219; border: 1px solid #1F2937; border-radius: 4px; padding: 1rem 1.2rem; }
.qc-compare-title { font-family: 'IBM Plex Mono', monospace; font-size: 0.62rem; letter-spacing: 0.14em; text-transform: uppercase; color: #4B5563; margin-bottom: 0.6rem; }
.qc-compare-val { font-family: 'IBM Plex Mono', monospace; font-size: 1.1rem; font-weight: 600; color: #EAEAEA; }
.qc-compare-sub { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; color: #374151; margin-top: 2px; }
.qc-compare-best { border-top: 2px solid #00E0A4; }
.qc-compare-val.positive { color: #00E0A4; }
.qc-compare-val.negative { color: #F87171; }

/* ══ GROWTH PROJECTION ══════════════════════════════════════════════════════ */
.qc-growth-bar-row { display:flex; align-items:center; gap:10px; margin-bottom:6px; }
.qc-growth-label { font-family:'IBM Plex Mono',monospace; font-size:0.62rem; color:#4B5563; width:50px; text-transform:uppercase; }
.qc-growth-bar-wrap { flex:1; background:#0E1219; border-radius:2px; height:12px; overflow:hidden; }
.qc-growth-bar-fill { height:100%; background:linear-gradient(90deg, rgba(0,224,164,0.38), #00E0A4); border-radius:2px; transition:width 0.4s; }
.qc-growth-value { font-family:'IBM Plex Mono',monospace; font-size:0.65rem; color:#9CA3AF; width:90px; text-align:right; }

/* ══ EXPORT BUTTON ══════════════════════════════════════════════════════════ */
.qc-export-wrap { display:flex; justify-content:flex-end; margin: 0.5rem 0 1.2rem 0; }

/* ══ WELCOME SCREEN ═════════════════════════════════════════════════════════ */
.qc-welcome { min-height: 70vh; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 3rem; text-align: center; }
.qc-welcome-logo { width: 56px; height: 56px; background: #00E0A4; clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%); margin: 0 auto 1.5rem auto; }
.qc-welcome-title { font-family: 'IBM Plex Mono', monospace; font-size: 1.8rem; font-weight: 600; letter-spacing: 0.15em; color: #EAEAEA; margin-bottom: 0.5rem; }
.qc-welcome-title span { color: #00E0A4; }
.qc-welcome-sub { font-family: 'IBM Plex Sans', sans-serif; font-size: 0.88rem; color: #4B5563; margin-bottom: 2.5rem; max-width: 480px; line-height: 1.6; }
.qc-welcome-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; max-width: 680px; width: 100%; margin-top: 1rem; }
.qc-welcome-card { background: #0E1219; border: 1px solid #1F2937; border-radius: 6px; padding: 1.2rem 1.4rem; text-align: left; border-left: 2px solid #00E0A4; }
.qc-welcome-card-title { font-family: 'IBM Plex Mono', monospace; font-size: 0.72rem; font-weight: 600; letter-spacing: 0.1em; color: #00E0A4; text-transform: uppercase; margin-bottom: 0.5rem; }
.qc-welcome-card-body { font-family: 'IBM Plex Sans', sans-serif; font-size: 0.77rem; color: #6B7280; line-height: 1.6; }
.qc-welcome-steps { display: flex; gap: 12px; margin-top: 2rem; max-width: 600px; }
.qc-step { flex: 1; background: #0C1018; border: 1px solid #1F2937; border-radius: 4px; padding: 0.7rem 0.9rem; text-align: center; }
.qc-step-num { font-family: 'IBM Plex Mono', monospace; font-size: 1.1rem; font-weight: 600; color: #1F2937; margin-bottom: 2px; }
.qc-step-label { font-family: 'IBM Plex Mono', monospace; font-size: 0.58rem; color: #374151; letter-spacing: 0.08em; text-transform: uppercase; }

/* ══ BOTTOM NAV ═════════════════════════════════════════════════════════════ */
.qc-bottom-nav { position: fixed; bottom: 0; left: 0; right: 0; background: #0C1018; border-top: 1px solid #1F2937; display: flex; align-items: center; justify-content: center; gap: 0; height: 42px; z-index: 200; }
.qc-nav-item { font-family: 'IBM Plex Mono', monospace; font-size: 0.6rem; font-weight: 500; letter-spacing: 0.14em; color: #374151; text-transform: uppercase; padding: 0 2rem; height: 100%; display: flex; align-items: center; gap: 6px; border-right: 1px solid #1F2937; cursor: default; }
.qc-nav-item:first-child { border-left: 1px solid #1F2937; }
.qc-nav-item.active { color: #00E0A4; }
.qc-nav-dot { width: 4px; height: 4px; background: #00E0A4; border-radius: 50%; }

/* ══ FOOTER ═════════════════════════════════════════════════════════════════ */
.qc-footer { margin: 3rem 0 3.5rem 0; padding-top: 1rem; border-top: 1px solid #1F2937; display: flex; align-items: center; justify-content: space-between; }
.qc-footer-left { font-family: 'IBM Plex Mono', monospace; font-size: 0.58rem; color: #1F2937; letter-spacing: 0.1em; }
.qc-footer-right { font-family: 'IBM Plex Mono', monospace; font-size: 0.58rem; color: #1F2937; letter-spacing: 0.05em; }
.qc-divider { height: 1px; background: #1F2937; margin: 1.5rem 0; }

/* Streamlit overrides */
[data-testid="metric-container"] { background: transparent !important; }
.stAlert { background: #0E1219 !important; border: 1px solid #1F2937 !important; border-radius: 4px !important; color: #6B7280 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.75rem !important; }
[data-testid="stSpinner"] > div { border-top-color: #00E0A4 !important; }

/* ══ SIDEBAR ═════════════════════════════════════════════════════════════════ */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #090C13 0%, #0A0D14 100%) !important; border-right: 1px solid #1A2030 !important; min-width: 260px; }
[data-testid="stSidebar"][aria-expanded="true"] { min-width: 260px !important; display: flex !important; }
[data-testid="stSidebar"][aria-expanded="false"] { min-width: 0 !important; width: 0 !important; }
[data-testid="collapsedControl"] { display: flex !important; visibility: visible !important; opacity: 1 !important; }
[data-testid="stSidebar"] > div:first-child { padding: 0 !important; }
[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem !important;
    padding-right: 1.8rem !important;
    padding-bottom: 2rem !important;
    padding-left: 2.5rem !important;
}
.qc-sb-brand { display: flex; align-items: center; gap: 10px; padding: 1.4rem 1.2rem 1rem 1.2rem; background: #080B11; border-bottom: 1px solid #1A2030; margin: 0 -1.2rem 1.2rem -1.2rem; }
.qc-sb-logo { width: 24px; height: 24px; background: #00E0A4; clip-path: polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%); flex-shrink: 0; }
.qc-sb-brand-name { font-family: 'IBM Plex Mono', monospace; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.22em; color: #EAEAEA; line-height: 1; }
.qc-sb-brand-name span { color: #00E0A4; }
.qc-sb-brand-sub { font-family: 'IBM Plex Mono', monospace; font-size: 0.55rem; color: #2D3748; letter-spacing: 0.12em; text-transform: uppercase; margin-top: 3px; }
.qc-sb-divider { height: 1px; background: linear-gradient(90deg, transparent, #1F2937 40%, rgba(0,224,164,0.08) 60%, transparent); margin: 0.2rem 0 1rem 0; }
.qc-sb-section-label { font-family: 'IBM Plex Mono', monospace !important; font-size: 0.58rem !important; font-weight: 700 !important; letter-spacing: 0.2em !important; color: #2D3748 !important; text-transform: uppercase !important; display: flex; align-items: center; gap: 6px; margin: 0.1rem 0 0.6rem 0; padding-bottom: 0.4rem; border-bottom: 1px solid #12161E; }
.qc-sb-section-icon { color: #00E0A4; font-size: 0.6rem; }
.qc-sb-gap { height: 1.1rem; }
.qc-sb-spacer { height: 1.6rem; }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] .stSelectbox label, [data-testid="stSidebar"] .stTextInput label, [data-testid="stSidebar"] .stSlider label, [data-testid="stSidebar"] .stDateInput label, [data-testid="stSidebar"] .stNumberInput label { font-family: 'IBM Plex Mono', monospace !important; font-size: 0.62rem !important; font-weight: 500 !important; letter-spacing: 0.1em !important; color: #3D4F65 !important; text-transform: uppercase !important; margin-bottom: 4px !important; }
[data-testid="stSidebar"] .stSelectbox > div { margin-bottom: 12px !important; }
[data-testid="stSidebar"] [data-baseweb="select"] { min-height: 56px !important; }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #0E1320 !important;
    border: 1px solid #1E2A3A !important;
    border-radius: 6px !important;
    min-height: 56px !important;
    display: flex !important;
    align-items: center !important;
    padding: 0 16px !important;
    color: #EAEAEA !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.85rem !important;
    line-height: 1.2 !important;
    transition: border-color 0.15s, box-shadow 0.15s !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] > div:hover { border-color: #00E0A4 !important; box-shadow: 0 0 0 2px rgba(0,224,164,0.06) !important; }
[data-testid="stSidebar"] [data-baseweb="select"] span { display: flex !important; align-items: center !important; }
[data-testid="stSidebar"] svg { color: #00E0A4 !important; }
[data-testid="stSidebar"] .stTextInput input { background: #0E1320 !important; border: 1px solid #1E2A3A !important; border-radius: 5px !important; color: #00E0A4 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.82rem !important; letter-spacing: 0.06em !important; padding: 0.4rem 0.7rem !important; }
[data-testid="stSidebar"] .stTextInput input:focus { border-color: #00E0A4 !important; box-shadow: 0 0 0 2px rgba(0,224,164,0.08) !important; outline: none !important; }
[data-testid="stSidebar"] .stTextInput input::placeholder { color: #2D3748 !important; font-style: italic; }
[data-testid="stSidebar"] .stDateInput input { background: #0E1320 !important; border: 1px solid #1E2A3A !important; border-radius: 5px !important; color: #C9D1D9 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.78rem !important; }
[data-testid="stSidebar"] .stDateInput input:focus { border-color: #00E0A4 !important; box-shadow: 0 0 0 2px rgba(0,224,164,0.08) !important; }
[data-testid="stSidebar"] .stNumberInput input { background: #0E1320 !important; border: 1px solid #1E2A3A !important; border-radius: 5px !important; color: #C9D1D9 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.80rem !important; }
[data-testid="stSidebar"] .stNumberInput input:focus { border-color: #00E0A4 !important; box-shadow: 0 0 0 2px rgba(0,224,164,0.08) !important; }
[data-testid="stSidebar"] .stNumberInput button { background: #11161F !important; border-color: #1E2A3A !important; color: #4B5563 !important; }
[data-testid="stSidebar"] [data-testid="stSlider"] > div > div > div { background: #00E0A4 !important; }
[data-testid="stSidebar"] [data-testid="stSlider"] > div > div { background: #1A2232 !important; }
[data-testid="stSidebar"] .stSlider [data-baseweb="slider"] [role="slider"] { background: #00E0A4 !important; border: 2px solid #0A0D14 !important; box-shadow: 0 0 6px rgba(0,224,164,0.38) !important; }
[data-testid="stSidebar"] .stButton > button { background: transparent !important; border: 1px solid #00E0A4 !important; color: #00E0A4 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.70rem !important; font-weight: 700 !important; letter-spacing: 0.18em !important; text-transform: uppercase !important; padding: 0.65rem 1rem !important; border-radius: 4px !important; width: 100% !important; position: relative !important; overflow: hidden !important; transition: all 0.18s ease !important; }
[data-testid="stSidebar"] .stButton > button:hover { background: #00E0A4 !important; color: #0A0D14 !important; box-shadow: 0 0 20px rgba(0,224,164,0.25), 0 0 4px rgba(0,224,164,0.50) !important; }
[data-testid="stSidebar"] .stButton > button:active { transform: scale(0.98) !important; }
.qc-sb-footer-note { font-family: 'IBM Plex Mono', monospace; font-size: 0.50rem; color: #1A2232; letter-spacing: 0.1em; text-transform: uppercase; text-align: center; margin-top: 1.2rem; padding-top: 0.8rem; border-top: 1px solid #12161E; }
[data-testid="stSidebar"] hr { border-color: #12161E !important; margin: 0.9rem 0 !important; }

/* Download button in main area */
.stDownloadButton > button { background: transparent !important; border: 1px solid rgba(0,224,164,0.19) !important; color: #00E0A4 !important; font-family: 'IBM Plex Mono', monospace !important; font-size: 0.68rem !important; font-weight: 600 !important; letter-spacing: 0.14em !important; text-transform: uppercase !important; padding: 0.5rem 1.2rem !important; border-radius: 3px !important; transition: all 0.15s !important; }
.stDownloadButton > button:hover { background: rgba(0,224,164,0.08) !important; border-color: #00E0A4 !important; }
/* spacing between widgets */

[data-testid="stSidebar"] .stSelectbox,
[data-testid="stSidebar"] .stDateInput,
[data-testid="stSidebar"] .stNumberInput,
[data-testid="stSidebar"] .stSlider,
[data-testid="stSidebar"] .stTextInput{

    margin-bottom:18px !important;
}

/* slightly more spacing for labels */

[data-testid="stSidebar"] label{

    margin-bottom:8px !important;

    display:block !important;
}
</style>
""", unsafe_allow_html=True)

# ── Python imports ─────────────────────────────────────────────────────────
import pandas as pd
import numpy as np

from data.fetch_data          import fetch_ohlcv, get_ticker_info
from data.preprocess          import preprocess
from strategies               import ma_signals, rsi_signals, random_signals
from engine.backtester        import BacktestEngine
from analytics.performance    import compute_performance_summary
from dashboard.charts         import candlestick_chart, equity_curve_chart, monthly_returns_heatmap
from dashboard.tables         import render_trade_table
from utils.constants          import (STRATEGY_MA, STRATEGY_RSI, STRATEGY_RANDOM,
                                      INITIAL_CAPITAL, CATEGORY_TICKERS)
from utils.formatting         import fmt_currency, fmt_percent, fmt_ratio

# ── Ensure fpdf2 is available at startup (before the PDF button is hit) ──────
# This silently installs fpdf2 on cold starts (Streamlit Cloud, fresh venvs)
# where requirements.txt may not have been processed yet.
def _ensure_fpdf2() -> None:
    import subprocess, sys
    try:
        import fpdf as _m
        # Reject legacy fpdf v1 — it has no __version__ or version < 2
        _v = int(str(getattr(_m, "__version__", "1")).split(".")[0])
        if _v >= 2:
            return  # fpdf2 already installed and correct
        # v1 found — remove it before installing v2
        subprocess.check_call(
            [sys.executable, "-m", "pip", "uninstall", "fpdf", "-y"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        raise ImportError("fpdf v1 removed, reinstalling fpdf2")
    except ImportError:
        pass
    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "fpdf2>=2.7.9", "--quiet"],
        )
    except Exception:
        pass  # Will surface a clear error when PDF export is actually clicked

_ensure_fpdf2()


# ─────────────────────────────────────────────────────────────────────────────
# Category icons dictionary
# ─────────────────────────────────────────────────────────────────────────────
_CATEGORY_ICONS: dict = {
    "Tech": "⬡", "Finance": "◈", "Energy": "◉", "Consumer": "◎",
    "Healthcare": "⊕", "India": "⬡", "Crypto": "◈", "Custom": "✦",
}


# ─────────────────────────────────────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────────────────────────────────────
def render_sidebar() -> dict:
    """
    Professional quant terminal control panel sidebar.
    Returns a params dict consumed by the main pipeline.
    """
    import datetime

    with st.sidebar:
        st.markdown("""
        <div class="qc-sb-brand">
            <div class="qc-sb-logo"></div>
            <div>
                <div class="qc-sb-brand-name">QUANT<span>_CORE</span></div>
                <div class="qc-sb-brand-sub">Terminal v2.0</div>
            </div>
        </div>
        <div class="qc-sb-divider"></div>
        """, unsafe_allow_html=True)

        # ── INSTRUMENT ────────────────────────────────────────────────────
        st.markdown('<div class="qc-sb-section-label"><span class="qc-sb-section-icon">◈</span> Instrument</div>', unsafe_allow_html=True)

        categories = list(CATEGORY_TICKERS.keys())
        category = st.selectbox("Category", categories, index=0, key="sb_category")

        if category == "Custom":
            ticker_raw = st.text_input("Ticker Symbol", value="", placeholder="e.g. UBER, 005930.KS …", key="sb_custom_ticker")
            ticker = ticker_raw.strip().upper()
        else:
            icon    = _CATEGORY_ICONS.get(category, "◈")
            tickers = CATEGORY_TICKERS[category]
            selected = st.selectbox("Ticker Symbol", tickers, index=0, key=f"sb_ticker_{category}", format_func=lambda t: f"{icon}  {t}")
            ticker = selected

        st.markdown('<div class="qc-sb-gap"></div>', unsafe_allow_html=True)

        # ── DATE RANGE ────────────────────────────────────────────────────
        st.markdown('<div class="qc-sb-section-label"><span class="qc-sb-section-icon">◈</span> Date Range</div>', unsafe_allow_html=True)

        default_end   = datetime.date.today()
        default_start = default_end.replace(year=default_end.year - 3)

        start = st.date_input("Start Date", value=default_start, key="sb_start")
        end   = st.date_input("End Date",   value=default_end,   key="sb_end")

        st.markdown('<div class="qc-sb-gap"></div>', unsafe_allow_html=True)

        # ── STRATEGY ──────────────────────────────────────────────────────
        st.markdown('<div class="qc-sb-section-label"><span class="qc-sb-section-icon">◈</span> Strategy</div>', unsafe_allow_html=True)

        strategy = st.selectbox("Strategy", [STRATEGY_MA, STRATEGY_RSI, STRATEGY_RANDOM], key="sb_strategy")

        st.markdown('<div class="qc-sb-gap"></div>', unsafe_allow_html=True)

        # ── PARAMETERS ────────────────────────────────────────────────────
        st.markdown('<div class="qc-sb-section-label"><span class="qc-sb-section-icon">◈</span> Parameters</div>', unsafe_allow_html=True)

        if strategy == STRATEGY_MA:
            ma_short = int(st.slider("Short MA Window", 5.0, 50.0,  20.0, 1.0, key="sb_ma_short"))
            ma_long  = int(st.slider("Long MA Window",  20.0, 200.0, 50.0, 1.0, key="sb_ma_long"))
            rsi_window = rsi_oversold = rsi_overbought = None
        elif strategy == STRATEGY_RSI:
            rsi_window     = int(st.slider("RSI Window",       5.0,  30.0, 14.0, 1.0, key="sb_rsi_win"))
            rsi_oversold   = int(st.slider("Oversold Level",  10.0,  45.0, 30.0, 1.0, key="sb_rsi_os"))
            rsi_overbought = int(st.slider("Overbought Level", 55.0, 90.0, 70.0, 1.0, key="sb_rsi_ob"))
            ma_short = ma_long = None
        else:  # Random
            ma_short = ma_long = rsi_window = rsi_oversold = rsi_overbought = None
            st.info("Random signals will be generated for benchmarking.")

        st.markdown('<div class="qc-sb-gap"></div>', unsafe_allow_html=True)

        # ── CAPITAL ───────────────────────────────────────────────────────
        st.markdown('<div class="qc-sb-section-label"><span class="qc-sb-section-icon">◈</span> Capital</div>', unsafe_allow_html=True)

        initial_cap = st.number_input("Initial Capital ($)", min_value=1_000.0, max_value=10_000_000.0, value=float(INITIAL_CAPITAL), step=1_000.0, key="sb_capital")

        st.markdown('<div class="qc-sb-spacer"></div>', unsafe_allow_html=True)

        # ── RUN BUTTON ────────────────────────────────────────────────────
        run = st.button("▶  Execute Backtest", key="sb_run", use_container_width=True)

        st.markdown('<div class="qc-sb-footer-note">NOT FINANCIAL ADVICE · RESEARCH ONLY</div>', unsafe_allow_html=True)

    return {
        "ticker": ticker, "start": str(start), "end": str(end),
        "strategy": strategy,
        "ma_short": ma_short, "ma_long": ma_long,
        "rsi_window": rsi_window, "rsi_oversold": rsi_oversold, "rsi_overbought": rsi_overbought,
        "initial_cap": initial_cap, "run": run,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Strategy dispatcher
# ─────────────────────────────────────────────────────────────────────────────
def apply_strategy(df: pd.DataFrame, params: dict) -> pd.DataFrame:
    """Route df through the selected strategy and return the signal DataFrame."""
    strategy = params["strategy"]
    if strategy == STRATEGY_MA:
        return ma_signals(df, short_window=params["ma_short"], long_window=params["ma_long"])
    elif strategy == STRATEGY_RSI:
        return rsi_signals(df, window=params["rsi_window"], oversold=params["rsi_oversold"], overbought=params["rsi_overbought"])
    elif strategy == STRATEGY_RANDOM:
        return random_signals(df)
    return df


# ─────────────────────────────────────────────────────────────────────────────
# UI Components
# ─────────────────────────────────────────────────────────────────────────────
def render_topbar(subtitle: str = "") -> None:
    st.markdown(f"""
    <div class="qc-topbar">
        <div class="qc-topbar-brand">
            <div class="qc-topbar-logo"></div>
            <div class="qc-topbar-name">QUANT<span>_CORE</span></div>
        </div>
        <div class="qc-topbar-meta">
            <span class="qc-status-dot"></span>
            {"LIVE · " + subtitle if subtitle else "READY · v2.0"}
        </div>
    </div>
    """, unsafe_allow_html=True)


def section_header(label: str, icon: str = "◈") -> None:
    st.markdown(f"""
    <div class="qc-section-header">
        <div class="qc-section-line"></div>
        <div class="qc-section-label"><span>{icon}</span>{label}</div>
        <div class="qc-section-line"></div>
    </div>
    """, unsafe_allow_html=True)


def render_kpi_cards(perf: dict) -> None:
    """Terminal-style KPI cards — primary row."""
    final_val = perf["Final Portfolio ($)"]
    initial   = perf["Initial Capital ($)"]
    pnl       = final_val - initial
    tot_ret   = perf["Total Return"]
    sharpe    = perf["Sharpe Ratio"]
    mdd       = perf["Max Drawdown"]
    win_rate  = perf["Win Rate"]

    ret_class    = "positive" if tot_ret >= 0 else "negative"
    pnl_sign     = f"+{fmt_currency(pnl)}" if pnl >= 0 else fmt_currency(pnl)
    ret_str      = f"+{fmt_percent(tot_ret)}" if tot_ret >= 0 else fmt_percent(tot_ret)
    sharpe_class = "positive" if sharpe >= 1 else ("negative" if sharpe < 0 else "")

    st.markdown(f"""
    <div class="qc-kpi-grid">
        <div class="qc-kpi-card">
            <div class="qc-kpi-label">Total Return</div>
            <div class="qc-kpi-value {ret_class}">{ret_str}</div>
            <div class="qc-kpi-sub">P&L {pnl_sign}</div>
        </div>
        <div class="qc-kpi-card">
            <div class="qc-kpi-label">Sharpe Ratio</div>
            <div class="qc-kpi-value {sharpe_class}">{fmt_ratio(sharpe, 3)}</div>
            <div class="qc-kpi-sub">Ann. risk-adjusted</div>
        </div>
        <div class="qc-kpi-card">
            <div class="qc-kpi-label">Win Rate</div>
            <div class="qc-kpi-value">{fmt_percent(win_rate)}</div>
            <div class="qc-kpi-sub">{perf['Total Trades']} trades total</div>
        </div>
        <div class="qc-kpi-card">
            <div class="qc-kpi-label">Max Drawdown</div>
            <div class="qc-kpi-value negative">{fmt_percent(mdd)}</div>
            <div class="qc-kpi-sub">Peak-to-trough</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    vol     = perf["Volatility"]
    ann_ret = perf["Annualised Return"]
    calmar  = perf["Calmar Ratio"]
    wl      = perf["Avg Win/Loss"]

    st.markdown(f"""
    <div class="qc-metric-row">
        <div class="qc-metric-mini">
            <span class="qc-metric-mini-label">Final Value</span>
            <span class="qc-metric-mini-value">{fmt_currency(final_val)}</span>
        </div>
        <div class="qc-metric-mini">
            <span class="qc-metric-mini-label">Ann. Return</span>
            <span class="qc-metric-mini-value">{fmt_percent(ann_ret)}</span>
        </div>
        <div class="qc-metric-mini">
            <span class="qc-metric-mini-label">Volatility</span>
            <span class="qc-metric-mini-value">{fmt_percent(vol)}</span>
        </div>
        <div class="qc-metric-mini">
            <span class="qc-metric-mini-label">Calmar Ratio</span>
            <span class="qc-metric-mini-value">{fmt_ratio(calmar, 2)}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_strategy_metrics(perf: dict, trade_log: pd.DataFrame) -> None:
    """Advanced strategy metrics: Profit Factor, Avg Hold, Expectancy, Kelly."""

    if not trade_log.empty:
        wins   = trade_log.loc[trade_log["P&L ($)"] > 0,  "P&L ($)"].sum()
        losses = trade_log.loc[trade_log["P&L ($)"] <= 0, "P&L ($)"].abs().sum()
        profit_factor = round(wins / losses, 2) if losses > 0 else float("inf")
        pf_str   = f"{profit_factor:.2f}" if profit_factor != float("inf") else "∞"
        pf_class = "accent" if profit_factor >= 1.5 else ""

        try:
            entries  = pd.to_datetime(trade_log["Entry Date"])
            exits    = pd.to_datetime(trade_log["Exit Date"])
            avg_hold = int(round((exits - entries).dt.days.mean()))
            hold_str = f"{avg_hold}d"
        except Exception:
            hold_str = "N/A"

        wr         = perf["Win Rate"]
        avg_win    = trade_log.loc[trade_log["P&L ($)"] > 0,  "P&L ($)"].mean() if wins  > 0 else 0
        avg_loss   = trade_log.loc[trade_log["P&L ($)"] <= 0, "P&L ($)"].abs().mean() if losses > 0 else 0
        expectancy = wr * avg_win - (1 - wr) * avg_loss
        exp_str    = f"${expectancy:+.2f}"
        exp_class  = "accent" if expectancy > 0 else ""

        wl    = perf["Avg Win/Loss"]
        kelly = wr - (1 - wr) / wl if wl > 0 else 0.0
        kelly_str   = f"{kelly * 100:.1f}%"
        kelly_class = "accent" if kelly > 0 else ""
    else:
        pf_str = hold_str = exp_str = kelly_str = "—"
        pf_class = exp_class = kelly_class = ""

    st.markdown(f"""
    <div class="qc-strat-grid">
        <div class="qc-strat-card">
            <div class="qc-strat-card-label">Profit Factor</div>
            <div class="qc-strat-card-value {pf_class}">{pf_str}</div>
        </div>
        <div class="qc-strat-card">
            <div class="qc-strat-card-label">Avg Hold Time</div>
            <div class="qc-strat-card-value">{hold_str}</div>
        </div>
        <div class="qc-strat-card">
            <div class="qc-strat-card-label">Expectancy / Trade</div>
            <div class="qc-strat-card-value {exp_class}">{exp_str}</div>
        </div>
        <div class="qc-strat-card">
            <div class="qc-strat-card-label">Kelly Criterion</div>
            <div class="qc-strat-card-value {kelly_class}">{kelly_str}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_comparison_section(df: pd.DataFrame, params: dict, initial_cap: float) -> None:
    """
    Strategy Comparison: MA vs RSI vs Random.
    Demonstrates: random module, list comprehensions, dictionaries.
    """
    section_header("STRATEGY COMPARISON", "◈")

    with st.spinner("Running comparison across all strategies …"):
        engine = BacktestEngine(initial_capital=initial_cap)

        # List of (strategy_name, signal_df) tuples
        comparison_strategies: list[tuple] = [
            (STRATEGY_MA,     ma_signals(df, short_window=20, long_window=50)),
            (STRATEGY_RSI,    rsi_signals(df, window=14, oversold=30, overbought=70)),
            (STRATEGY_RANDOM, random_signals(df)),
        ]

        # Dictionary of results
        comparison_results: dict = {
            name: compute_performance_summary(engine.run(sig_df))
            for name, sig_df in comparison_strategies
        }

    # Find best strategy by Sharpe — lambda for ranking
    best_strategy = max(
        comparison_results.keys(),
        key=lambda s: comparison_results[s]["Sharpe Ratio"]
    )

    cards_html = ""
    for name, res in comparison_results.items():
        tr     = res["Total Return"]
        sh     = res["Sharpe Ratio"]
        mdd    = res["Max Drawdown"]
        wr     = res["Win Rate"]
        is_best = name == best_strategy

        tr_class = "positive" if tr >= 0 else "negative"
        best_cls = "qc-compare-best" if is_best else ""

        cards_html += f"""
        <div class="qc-compare-card {best_cls}">
            <div class="qc-compare-title">{'★ ' if is_best else ''}{name}</div>
            <div class="qc-compare-val {tr_class}">{('+' if tr >= 0 else '')}{fmt_percent(tr)}</div>
            <div class="qc-compare-sub">Sharpe {fmt_ratio(sh,2)} · WR {fmt_percent(wr)} · MDD {fmt_percent(mdd)}</div>
        </div>
        """

    import textwrap
    st.markdown(f'<div class="qc-compare-grid">{textwrap.dedent(cards_html)}</div>', unsafe_allow_html=True)


def render_compound_growth(perf: dict) -> None:
    """
    Compound growth projection using recursive BacktestEngine.compound_growth().
    Demonstrates: recursion, list comprehensions, tuples.
    """
    section_header("COMPOUND GROWTH PROJECTION", "◈")

    initial  = perf["Initial Capital ($)"]
    ann_rate = perf["Annualised Return"]

    # List of (year, projected) tuples — using recursion
    years_list = [1, 2, 3, 5, 10, 15, 20]
    projections: list[tuple] = [
        (yr, BacktestEngine.compound_growth(initial, ann_rate, yr))
        for yr in years_list
    ]

    # Find max for bar scaling
    max_proj = max(p for _, p in projections)

    bars_html = ""
    for yr, val in projections:
        pct    = (val / max_proj * 100) if max_proj > 0 else 0
        gain   = val - initial
        g_sign = "+" if gain >= 0 else ""
        bars_html += f"""
        <div class="qc-growth-bar-row">
            <div class="qc-growth-label">Yr {yr:>2}</div>
            <div class="qc-growth-bar-wrap">
                <div class="qc-growth-bar-fill" style="width:{pct:.1f}%"></div>
            </div>
            <div class="qc-growth-value">{fmt_currency(val)}&nbsp;({g_sign}{fmt_percent(gain/initial if initial else 0)})</div>
        </div>
        """

    import textwrap
    st.markdown(f"""<div style="background:#0E1219;border:1px solid #1F2937;border-radius:4px;padding:1.2rem 1.4rem;"><div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#4B5563;letter-spacing:0.14em;text-transform:uppercase;margin-bottom:1rem;">At {ann_rate*100:.2f}% annualised return · Initial capital {fmt_currency(initial)}</div>{textwrap.dedent(bars_html).strip()}</div>""", unsafe_allow_html=True)


def render_trade_terminal(trade_log: pd.DataFrame) -> None:
    """Execution-terminal styled trade history."""
    n      = len(trade_log) if not trade_log.empty else 0
    wins   = int((trade_log["P&L ($)"] > 0).sum()) if not trade_log.empty else 0
    losses = n - wins

    st.markdown(f"""
    <div class="qc-table-header">
        <span class="qc-table-title">◈ &nbsp;Execution Log</span>
        <span class="qc-table-badge">{n} TRADES &nbsp;·&nbsp; {wins}W / {losses}L</span>
    </div>
    """, unsafe_allow_html=True)

    render_trade_table(trade_log)


def render_bottom_nav() -> None:
    st.markdown("""
    <div class="qc-bottom-nav">
        <div class="qc-nav-item active"><div class="qc-nav-dot"></div>Dashboard</div>
        <div class="qc-nav-item">Strategies</div>
        <div class="qc-nav-item">Analytics</div>
        <div class="qc-nav-item">History</div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# Main app
# ─────────────────────────────────────────────────────────────────────────────
def main() -> None:
    params = render_sidebar()
    render_topbar()


    # ── Welcome screen ────────────────────────────────────────────────────
    if "result" not in st.session_state and not params["run"]:
        st.markdown("""
        <div class="qc-welcome">
            <div class="qc-welcome-logo"></div>
            <div class="qc-welcome-title">QUANT<span>_CORE</span></div>
            <div class="qc-welcome-sub">
                Professional backtesting terminal for quantitative trading strategies.
                Select a ticker, configure your strategy, and execute.
            </div>
            <div class="qc-welcome-steps">
                <div class="qc-step"><div class="qc-step-num">01</div><div class="qc-step-label">Select Ticker</div></div>
                <div class="qc-step"><div class="qc-step-num">02</div><div class="qc-step-label">Choose Strategy</div></div>
                <div class="qc-step"><div class="qc-step-num">03</div><div class="qc-step-label">Set Parameters</div></div>
                <div class="qc-step"><div class="qc-step-num">04</div><div class="qc-step-label">Run Backtest</div></div>
            </div>
            <div class="qc-welcome-grid">
                <div class="qc-welcome-card">
                    <div class="qc-welcome-card-title">⟋ MA Crossover</div>
                    <div class="qc-welcome-card-body">BUY on golden cross (short MA above long MA).<br>SELL on death cross.</div>
                </div>
                <div class="qc-welcome-card">
                    <div class="qc-welcome-card-title">⟋ RSI Strategy</div>
                    <div class="qc-welcome-card-body">BUY when RSI exits oversold zone (&lt; 30).<br>SELL when RSI exits overbought zone (&gt; 70).</div>
                </div>
                <div class="qc-welcome-card">
                    <div class="qc-welcome-card-title">⟋ Random Signals</div>
                    <div class="qc-welcome-card-body">Randomised buy/sell signals for benchmark comparison against systematic strategies.</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        render_bottom_nav()
        return

    # ── Execute pipeline ──────────────────────────────────────────────────
    if params["run"]:
        ticker = params["ticker"]
        if not ticker:
            st.error("ERR_001 · No ticker symbol provided.")
            return

        with st.spinner(f"Fetching market data  ·  {ticker}"):
            raw_df = fetch_ohlcv(ticker, params["start"], params["end"])

        if raw_df is None or raw_df.empty:
            st.error(f"ERR_002 · No data returned for **{ticker}** ({params['start']} → {params['end']}). Verify the symbol and date range.")
            return

        with st.spinner("Generating signals …"):
            df        = preprocess(raw_df)
            signal_df = apply_strategy(df, params)

        with st.spinner("Simulating trades …"):
            engine = BacktestEngine(initial_capital=params["initial_cap"])
            result = engine.run(signal_df)

        with st.spinner("Computing analytics …"):
            perf = compute_performance_summary(result)

        st.session_state["result"]    = result
        st.session_state["perf"]      = perf
        st.session_state["signal_df"] = signal_df
        st.session_state["df"]        = df
        st.session_state["params"]    = params

    # ── Render results ────────────────────────────────────────────────────
    if "result" not in st.session_state:
        return

    result       = st.session_state["result"]
    perf         = st.session_state["perf"]
    signal_df    = st.session_state["signal_df"]
    df           = st.session_state["df"]
    saved_params = st.session_state["params"]

    ticker   = saved_params["ticker"]
    strategy = saved_params["strategy"]
    info     = get_ticker_info(ticker)

    # ── Ticker header ─────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="qc-ticker-block">
        <div>
            <div class="qc-ticker-symbol">{ticker}</div>
            <div class="qc-ticker-name">{info.get('name', ticker)}</div>
        </div>
        <div class="qc-ticker-strategy">{strategy}</div>
        <div class="qc-ticker-range">{saved_params['start']}<br>→ {saved_params['end']}</div>
    </div>
    """, unsafe_allow_html=True)

    # ── PDF Export Button ─────────────────────────────────────────────────
    col_exp, col_pad = st.columns([1, 5])
    with col_exp:
        if st.button("⬇  Export PDF Report", key="btn_export"):
            with st.spinner("Generating institutional PDF report …"):
                try:
                    from reports.pdf_exporter import generate_pdf_report
                    pdf_bytes = generate_pdf_report(
                        perf=perf,
                        params=saved_params,
                        trade_log=result.trade_log,
                        equity=result.equity_curve,
                        ticker_info=info,
                    )
                    st.session_state["pdf_bytes"] = pdf_bytes
                    st.success("Report generated!")
                except Exception as e:
                    st.error(f"PDF generation failed: {e}")

    if "pdf_bytes" in st.session_state:
        import datetime as _dt
        with col_exp:
            st.download_button(
                label="⬇  Download Report",
                data=st.session_state["pdf_bytes"],
                file_name=f"{ticker}_{_dt.date.today().isoformat()}_quant_report.pdf",
                mime="application/pdf",
                key="dl_pdf",
            )

    # ── Performance overview ──────────────────────────────────────────────
    section_header("PERFORMANCE OVERVIEW", "◈")
    render_kpi_cards(perf)

    # ── Strategy analytics ────────────────────────────────────────────────
    section_header("STRATEGY ANALYTICS", "◈")
    render_strategy_metrics(perf, result.trade_log)

    # ── Charts ────────────────────────────────────────────────────────────
    section_header("MARKET ANALYSIS", "◈")

    tab1, tab2, tab3 = st.tabs(["  PRICE & SIGNALS  ", "  EQUITY CURVE  ", "  MONTHLY RETURNS  "])

    _chart_layout = dict(paper_bgcolor="#0C1018", plot_bgcolor="#0C1018", font_family="IBM Plex Mono", font_color="#6B7280")

    with tab1:
        fig_cs = candlestick_chart(signal_df, ticker=ticker, strategy_name=strategy)
        fig_cs.update_layout(**_chart_layout, height=560)
        st.plotly_chart(fig_cs, use_container_width=True)

    with tab2:
        if not result.equity_curve.empty:
            fig_eq = equity_curve_chart(result.equity_curve, saved_params["initial_cap"], ticker)
            fig_eq.update_layout(**_chart_layout, height=480)
            st.plotly_chart(fig_eq, use_container_width=True)
        else:
            st.info("NO_DATA · No equity curve available.")

    with tab3:
        if not result.equity_curve.empty and len(result.equity_curve) > 20:
            fig_mh = monthly_returns_heatmap(result.equity_curve)
            fig_mh.update_layout(**_chart_layout, height=360)
            st.plotly_chart(fig_mh, use_container_width=True)
        else:
            st.info("NO_DATA · Insufficient bars for monthly heatmap (min 20 required).")

    # ── Strategy comparison ───────────────────────────────────────────────
    render_comparison_section(df, saved_params, saved_params["initial_cap"])

    # ── Compound growth projection ────────────────────────────────────────
    render_compound_growth(perf)

    # ── Execution log ─────────────────────────────────────────────────────
    section_header("EXECUTION LOG", "◈")
    render_trade_terminal(result.trade_log)

    # ── Footer ────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="qc-footer">
        <span class="qc-footer-left">QUANT_CORE TERMINAL · NOT FINANCIAL ADVICE · FOR RESEARCH ONLY</span>
        <span class="qc-footer-right">DATA: YAHOO FINANCE · ENGINE: v2.0.0</span>
    </div>
    """, unsafe_allow_html=True)

    render_bottom_nav()


if __name__ == "__main__":
    main()