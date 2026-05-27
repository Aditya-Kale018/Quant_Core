# utils/formatting.py
# ─────────────────────────────────────────────────────────────────────────────
# Formatting helpers — uses lambda functions for numeric formatting
# ─────────────────────────────────────────────────────────────────────────────

# Lambda-based formatters (demonstrating lambda usage)
_fmt_2dp    = lambda v: f"{v:,.2f}"
_fmt_sign   = lambda v: f"+{v:,.2f}" if v >= 0 else f"{v:,.2f}"


def fmt_currency(value: float, symbol: str = "$") -> str:
    """Format a dollar value: $1,234.56"""
    if abs(value) >= 1_000_000:
        return f"{symbol}{value/1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"{symbol}{value:,.0f}"
    return f"{symbol}{_fmt_2dp(value)}"


def fmt_percent(value: float) -> str:
    """Format a decimal ratio as percentage: 0.1234 → 12.34%"""
    return f"{value * 100:.2f}%"


def fmt_ratio(value: float, decimals: int = 2) -> str:
    """Format a ratio to fixed decimal places."""
    if value == float("inf"):
        return "∞"
    if value == float("-inf"):
        return "-∞"
    return f"{value:.{decimals}f}"


def fmt_days(days: int) -> str:
    """Format hold period in days."""
    if days >= 365:
        return f"{days/365:.1f}y"
    if days >= 30:
        return f"{days//30}mo {days%30}d"
    return f"{days}d"
