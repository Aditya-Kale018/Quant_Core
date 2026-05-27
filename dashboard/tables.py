# dashboard/tables.py
# ─────────────────────────────────────────────────────────────────────────────
# Trade log rendering for QUANT_CORE Terminal
# ─────────────────────────────────────────────────────────────────────────────

import pandas as pd
import streamlit as st


def render_trade_table(trade_log: pd.DataFrame) -> None:
    """
    Render a terminal-style trade execution log.
    Uses list comprehension for formatting and lambda for sorting.
    """
    if trade_log.empty:
        st.markdown("""
        <div style="
            background:#0E1219;border:1px solid #1F2937;border-radius:4px;
            padding:1.5rem;text-align:center;
            font-family:'IBM Plex Mono',monospace;font-size:0.72rem;color:#374151;
            letter-spacing:0.1em;
        ">
            NO TRADES EXECUTED · SIGNALS MAY NOT HAVE TRIGGERED IN THIS PERIOD
        </div>
        """, unsafe_allow_html=True)
        return

    # Format the trade log for display — list comprehension for pnl formatting
    display = trade_log.copy()

    # Format columns
    display["P&L ($)"]  = display["P&L ($)"].apply(lambda v: f"+${v:,.2f}" if v >= 0 else f"-${abs(v):,.2f}")
    display["P&L (%)"]  = display["P&L (%)"].apply(lambda v: f"+{v:.2f}%" if v >= 0 else f"{v:.2f}%")
    display["Entry Price"] = display["Entry Price"].apply(lambda v: f"${v:,.2f}")
    display["Exit Price"]  = display["Exit Price"].apply(lambda v: f"${v:,.2f}")
    display["Shares"]      = display["Shares"].apply(lambda v: f"{v:,.2f}")

    # Rename for display
    display = display.rename(columns={
        "Entry Date": "ENTRY",
        "Exit Date":  "EXIT",
        "Entry Price": "BUY @",
        "Exit Price":  "SELL @",
        "Shares":      "SHARES",
        "P&L ($)":     "P&L ($)",
        "P&L (%)":     "RETURN",
        "Type":        "TYPE",
    })

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ENTRY":   st.column_config.TextColumn("ENTRY",   width="small"),
            "EXIT":    st.column_config.TextColumn("EXIT",    width="small"),
            "BUY @":   st.column_config.TextColumn("BUY @",   width="small"),
            "SELL @":  st.column_config.TextColumn("SELL @",  width="small"),
            "SHARES":  st.column_config.TextColumn("SHARES",  width="small"),
            "P&L ($)": st.column_config.TextColumn("P&L ($)", width="small"),
            "RETURN":  st.column_config.TextColumn("RETURN",  width="small"),
            "TYPE":    st.column_config.TextColumn("TYPE",    width="small"),
        },
    )
