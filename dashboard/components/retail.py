"""Native workspace sections shared by the six-page retail application."""
from __future__ import annotations

from html import escape
import streamlit as st


def section(
    title: str,
    description: str,
    key: str,
    *,
    right_label: str | None = None,
) -> None:
    """Introduce a task section with optional right-aligned context label."""
    with st.container(key='ri_section_' + key):
        if right_label is not None:
            st.html(
                '<div class="ri-section-bar">'
                f'<h2 class="ri-section-title">{escape(title)}</h2>'
                f'<span class="ri-section-right">{escape(right_label)}</span>'
                '</div>'
            )
            if description:
                st.caption(description)
        else:
            st.subheader(title)
            if description:
                st.caption(description)


def page_header(
    title: str,
    description: str,
    *,
    breadcrumb: str | None = None,
    guide_markdown: str | None = None,
) -> None:
    """Render edge-to-edge white topbar, intro header, and inline page help."""
    crumb = breadcrumb or title
    with st.container(key='ri_topbar', height=60):
        st.html(
            '<div class="ri-topbar-inner">'
            '<div class="ri-crumb">'
            '<span class="ri-crumb-muted">Không gian làm việc</span>'
            '<span class="ri-crumb-sep">/</span>'
            f'<strong>{escape(crumb)}</strong>'
            '</div>'
            '<span class="ri-status-tag">'
            '<span class="ri-status-dot"></span>'
            'Dữ liệu nghiên cứu · SQLite đã lưu'
            '</span>'
            '</div>'
        )
    with st.container(key='ri_header'):
        intro_left, intro_right = st.columns([5.2, 1.0], vertical_alignment='bottom')
        with intro_left:
            st.title(title)
            with st.container(key='pro_subtitle'):
                st.caption(description)
        with intro_right:
            with st.popover('Hướng dẫn', icon=':material/info:'):
                st.markdown(
                    guide_markdown
                    or 'Dùng **VN2 Intelligence** để theo dõi dữ liệu lịch sử, dự báo H1–H3, đối chiếu cấu hình và kiểm tra quyết định đặt hàng đã lưu.'
                )
                st.caption('Số liệu hiển thị hoàn toàn từ SQLite và artifacts kiểm chứng; không tự huấn luyện lại trên bộ Test.')
