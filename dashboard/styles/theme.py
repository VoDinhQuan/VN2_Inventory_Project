"""Shared safe styling primitives using scoped HTML & keyed containers only."""
import html
import streamlit as st
from dashboard.styles.tokens import (
    BORDER,
    CARD_MUTED_SURFACE,
    CARD_SURFACE,
    FONT_FAMILY,
    MONO_FAMILY,
    PRIMARY,
    SIDEBAR_BORDER,
    SIDEBAR_MUTED,
    SIDEBAR_SURFACE,
    SIDEBAR_TEXT,
    STATUS_STYLES,
    TEXT_PRIMARY,
    TEXT_SECONDARY,
)


def inject_base_styles() -> None:
    """Apply lightweight, non-fragile font & keyed surface polish without touching private classes."""
    st.html(
        f"""
        <style>
        html, body, [class*="stApp"], h1, h2, h3, h4, h5, h6,
        [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
            font-family: {FONT_FAMILY};
        }}
        code, pre {{
            font-family: {MONO_FAMILY};
        }}
        .st-key-vn2_top_header {{
            background: {CARD_SURFACE};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 14px 18px 12px 18px;
            margin-bottom: 10px;
        }}
        .st-key-vn2_filter_bar {{
            background: {CARD_SURFACE};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 12px 16px 10px 16px;
            margin-bottom: 14px;
        }}
        .st-key-vn2_sidebar_brand {{
            background: {SIDEBAR_SURFACE};
            border: 1px solid {SIDEBAR_BORDER};
            border-radius: 8px;
            padding: 10px 12px;
            margin-bottom: 10px;
        }}
        .st-key-vn2_sidebar_brand h4 {{
            margin: 0;
            color: {SIDEBAR_TEXT};
            font-size: 14px;
            font-weight: 700;
            letter-spacing: 0.2px;
        }}
        .st-key-vn2_sidebar_brand p {{
            margin: 2px 0 0 0;
            color: {SIDEBAR_MUTED};
            font-size: 11px;
        }}
        .vn2-pill {{
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            line-height: 1.5;
            white-space: nowrap;
        }}
        .vn2-card {{
            background: {CARD_SURFACE};
            border: 1px solid {BORDER};
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 8px;
        }}
        .vn2-card-muted {{
            background: {CARD_MUTED_SURFACE};
            border: 1px solid {BORDER};
            border-radius: 8px;
            padding: 12px 14px;
        }}
        .vn2-title-row {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
        }}
        .vn2-breadcrumb {{
            color: {TEXT_SECONDARY};
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 2px;
        }}
        .vn2-meta-strip {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            align-items: center;
            margin-top: 6px;
        }}
        .vn2-meta-item {{
            color: {TEXT_SECONDARY};
            font-size: 12px;
            background: {CARD_MUTED_SURFACE};
            border: 1px solid {BORDER};
            border-radius: 6px;
            padding: 3px 8px;
        }}
        .vn2-meta-item strong {{
            color: {TEXT_PRIMARY};
        }}
        .vn2-flow-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 10px;
            align-items: stretch;
        }}
        .vn2-flow-step {{
            background: {CARD_MUTED_SURFACE};
            border: 1px solid {BORDER};
            border-left: 3px solid {PRIMARY};
            border-radius: 8px;
            padding: 10px 12px;
        }}
        .vn2-flow-step .step-kicker {{
            font-size: 11px;
            font-weight: 700;
            color: {TEXT_SECONDARY};
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}
        .vn2-flow-step .step-val {{
            font-size: 18px;
            font-weight: 700;
            color: {TEXT_PRIMARY};
            margin-top: 2px;
        }}
        .vn2-flow-step .step-sub {{
            font-size: 12px;
            color: {TEXT_SECONDARY};
            margin-top: 2px;
        }}
        </style>
        """
    )


def pill_html(text: str, tone: str = "neutral") -> str:
    """Return an accessible HTML status pill using semantic enterprise tones."""
    fg, bg, border = STATUS_STYLES.get(tone, STATUS_STYLES["neutral"])
    safe = html.escape(text)
    return (
        f'<span class="vn2-pill" style="color:{fg};background:{bg};'
        f'border:1px solid {border};">{safe}</span>'
    )
