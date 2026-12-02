"""KPI MetricCard, ComparisonCard, StatusBadge, and consistent number formatters."""
import numpy as np
import streamlit as st
from dashboard.styles.theme import pill_html
from dashboard.styles.tokens import BORDER, CARD_SURFACE, TEXT_PRIMARY, TEXT_SECONDARY


def format_number(value: float | int | None, decimals: int = 1) -> str:
    """Format number with Vietnamese dot thousands / comma decimal separators."""
    if value is None or not np.isfinite(float(value)):
        return "Không xác định"
    val = float(value)
    return f"{val:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def format_int(value: float | int | None) -> str:
    if value is None or not np.isfinite(float(value)):
        return "Không xác định"
    return f"{int(round(float(value))):,}".replace(",", ".")


def format_eur(value: float | None, decimals: int = 1) -> str:
    txt = format_number(value, decimals)
    return txt if txt == "Không xác định" else f"{txt} EUR"


def format_pct(value: float | None, decimals: int = 2, *, ratio: bool = True) -> str:
    if value is None or not np.isfinite(float(value)):
        return "Không xác định"
    pct = float(value) * 100.0 if ratio else float(value)
    return f"{format_number(pct, decimals)} %"


def status_badge(label: str, *, tone: str = "neutral", icon: str | None = None, inline: bool = False) -> None:
    """Render an accessible status pill with semantic color and icon/text."""
    if inline:
        st.html(pill_html(label, tone))
        return
    color_map = {
        "success": "green",
        "warning": "orange",
        "danger": "red",
        "info": "blue",
        "primary": "primary",
        "neutral": "gray",
    }
    st.badge(label, icon=icon, color=color_map.get(tone, "gray"))  # type: ignore[arg-type]


def metric_card(
    label: str,
    value: float | int | None,
    unit: str = "",
    *,
    help: str = "",
    decimals: int = 1,
    delta: str | float | None = None,
    delta_color: str = "normal",
    delta_arrow: str = "auto",
    delta_description: str | None = None,
    icon: str | None = None,
    chart_data: list[float] | None = None,
    chart_type: str = "line",
    height: str | int = "stretch",
) -> None:
    """Enterprise KPI card built on native st.metric with sparkline, delta, and tooltip."""
    formatted = format_number(value, decimals)
    display_val = formatted if (formatted == "Không xác định" or not unit) else f"{formatted} {unit}"
    st.metric(
        label=label,
        value=display_val,
        delta=delta,
        delta_color=delta_color,  # type: ignore[arg-type]
        delta_arrow=delta_arrow,  # type: ignore[arg-type]
        delta_description=delta_description,
        help=help or None,
        icon=icon,
        border=True,
        height=height,  # type: ignore[arg-type]
        chart_data=chart_data,
        chart_type=chart_type,  # type: ignore[arg-type]
    )


def comparison_card(
    title: str,
    primary_label: str,
    primary_value: str,
    secondary_label: str,
    secondary_value: str,
    *,
    delta_text: str | None = None,
    tone: str = "info",
    caption: str | None = None,
) -> None:
    """Side-by-side comparison card for baseline vs scenario/selected comparison."""
    pill = pill_html(delta_text, tone) if delta_text else ""
    cap_html = f'<div style="color:{TEXT_SECONDARY};font-size:12px;margin-top:8px;">{caption}</div>' if caption else ""
    st.html(
        f"""
        <div class="vn2-card" style="background:{CARD_SURFACE};border:1px solid {BORDER};">
            <div class="vn2-title-row">
                <span style="font-size:13px;font-weight:700;color:{TEXT_PRIMARY};">{title}</span>
                {pill}
            </div>
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:10px;">
                <div style="background:#F8FAFC;border:1px solid {BORDER};border-radius:8px;padding:8px 10px;">
                    <div style="font-size:11px;color:{TEXT_SECONDARY};font-weight:600;">{primary_label}</div>
                    <div style="font-size:18px;font-weight:700;color:{TEXT_PRIMARY};margin-top:2px;">{primary_value}</div>
                </div>
                <div style="background:#F8FAFC;border:1px solid {BORDER};border-radius:8px;padding:8px 10px;">
                    <div style="font-size:11px;color:{TEXT_SECONDARY};font-weight:600;">{secondary_label}</div>
                    <div style="font-size:18px;font-weight:700;color:{TEXT_PRIMARY};margin-top:2px;">{secondary_value}</div>
                </div>
            </div>
            {cap_html}
        </div>
        """
    )
