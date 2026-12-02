"""Structured AlertPanel component with explicit rule/source disclosure."""
import html
import streamlit as st
from dashboard.styles.tokens import STATUS_STYLES, TEXT_PRIMARY, TEXT_SECONDARY


def alert_panel(
    title: str,
    message: str,
    *,
    tone: str = "info",
    rule: str | None = None,
) -> None:
    """Render a clean semantic alert banner with border accent and rule caption."""
    fg, bg, border = STATUS_STYLES.get(tone, STATUS_STYLES["info"])
    rule_html = (
        f'<div style="margin-top:4px;font-size:11px;color:{TEXT_SECONDARY};">'
        f"<strong>Quy tắc:</strong> {html.escape(rule)}</div>"
        if rule
        else ""
    )
    st.html(
        f"""
        <div style="background:{bg};border:1px solid {border};border-left:4px solid {fg};
                    border-radius:8px;padding:10px 14px;margin-bottom:10px;">
            <div style="font-size:13px;font-weight:700;color:{fg};">{html.escape(title)}</div>
            <div style="font-size:13px;color:{TEXT_PRIMARY};margin-top:2px;line-height:1.45;">
                {html.escape(message)}
            </div>
            {rule_html}
        </div>
        """
    )
