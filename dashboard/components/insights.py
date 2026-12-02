"""InsightCard component rendering grounded insights from Business Insights Engine."""
import html
import streamlit as st
from dashboard.services.insights import Insight
from dashboard.styles.theme import pill_html
from dashboard.styles.tokens import BORDER, STATUS_STYLES, TEXT_PRIMARY, TEXT_SECONDARY


def insight_card(insight: Insight) -> None:
    """Render a single equal-height analytical insight card with rule and source provenance."""
    fg, _, _ = STATUS_STYLES.get(insight.tone, STATUS_STYLES["info"])
    pill = pill_html(insight.metric_highlight, insight.tone)
    with st.container(border=True, height="stretch"):
        st.html(
            f"""
            <div style="border-top:3px solid {fg};padding-top:8px;margin-top:-4px;">
                <div class="vn2-title-row">
                    <span style="font-size:13px;font-weight:700;color:{TEXT_PRIMARY};">{html.escape(insight.title)}</span>
                    {pill}
                </div>
                <div style="font-size:13px;color:{TEXT_PRIMARY};margin-top:6px;line-height:1.45;">
                    {html.escape(insight.summary)}
                </div>
            </div>
            """
        )
        st.space("stretch")
        st.html(
            f"""
            <div style="font-size:11px;color:{TEXT_SECONDARY};padding-top:6px;border-top:1px solid {BORDER};">
                <strong>Nguồn:</strong> {html.escape(insight.source)} ·
                <strong>Quy tắc:</strong> {html.escape(insight.rule_or_formula)}
            </div>
            """
        )


def insights_grid(insights: list[Insight], *, columns: int = 3) -> None:
    """Render a responsive row/grid of grounded InsightCards."""
    if not insights:
        return
    cols = st.columns(min(columns, len(insights)))
    for idx, item in enumerate(insights):
        with cols[idx % len(cols)]:
            insight_card(item)
