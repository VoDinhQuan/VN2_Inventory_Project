"""Consistent Empty, Loading, and Error state components."""
import streamlit as st
from dashboard.styles.tokens import BORDER, CARD_SURFACE, DANGER, INFO, TEXT_PRIMARY, TEXT_SECONDARY


def empty_state(
    title: str,
    message: str,
    *,
    action_hint: str | None = None,
    icon: str = ":material/inbox:",
) -> None:
    """Display an explicit empty state without fabricating fallback data."""
    with st.container(border=True):
        st.markdown(f"#### {icon} {title}")
        st.write(message)
        if action_hint:
            st.caption(f"Gợi ý: {action_hint}")


def loading_state(message: str = "Đang tải dữ liệu đã kiểm chứng…", *, height: int = 120):
    """Return a clean skeleton placeholder context manager for heavy sections."""
    return st.skeleton(height=height)


def error_state(title: str, detail: str, *, recovery_hint: str | None = None) -> None:
    """Display an actionable error state when database or artifacts fail validation."""
    st.error(detail, title=title, icon=":material/error:")
    if recovery_hint:
        st.caption(recovery_hint)


def scope_banner_card(title: str, body: str, tone: str = "info") -> None:
    """Lightweight bordered notice banner."""
    accent = INFO if tone == "info" else DANGER if tone == "danger" else TEXT_SECONDARY
    st.html(
        f'<div class="vn2-card" style="border-left:4px solid {accent};background:{CARD_SURFACE};'
        f'border-color:{BORDER};">'
        f'<div style="font-weight:700;color:{TEXT_PRIMARY};font-size:14px;">{title}</div>'
        f'<div style="color:{TEXT_SECONDARY};font-size:13px;margin-top:3px;">{body}</div>'
        f"</div>"
    )
