"""Layout shell components: PageHeader, Breadcrumb, SectionHeader, MethodologyInfo, ExportPanel."""
import html
import streamlit as st
from dashboard.styles.theme import pill_html
from dashboard.styles.tokens import BORDER, CARD_MUTED_SURFACE, TEXT_PRIMARY, TEXT_SECONDARY


def breadcrumb(section: str, page_title: str) -> None:
    """Render concise navigation breadcrumb."""
    st.html(
        f'<div class="vn2-breadcrumb">VN2 INTELLIGENCE / {html.escape(section)} / '
        f'<span style="color:{TEXT_PRIMARY};">{html.escape(page_title)}</span></div>'
    )


def page_header(
    section: str,
    page_title: str,
    *,
    subtitle: str,
    scope_text: str,
    run_label: str,
    data_status: str = "Dữ liệu mô phỏng lịch sử (Đã xác minh)",
    horizon_or_origin: str = "157 tuần lịch sử + 8 tuần Official Test",
    page_icon: str | None = None,
) -> None:
    """Unified Enterprise Page Header with breadcrumb, single st.title, and context pills."""
    with st.container(key="vn2_top_header"):
        top_left, top_right = st.columns([0.65, 0.35], vertical_alignment="center")
        with top_left:
            breadcrumb(section, page_title)
        with top_right:
            with st.container(horizontal=True, horizontal_alignment="right"):
                st.html(
                    pill_html(data_status, "info")
                    + " "
                    + pill_html("V1 Frozen · V2 Chưa triển khai", "neutral")
                )
        st.title(page_title)
        st.caption(subtitle)
        st.html(
            f"""
            <div class="vn2-meta-strip">
                <span class="vn2-meta-item"><strong>Phạm vi:</strong> {html.escape(scope_text)}</span>
                <span class="vn2-meta-item"><strong>Cấu hình:</strong> {html.escape(run_label)}</span>
                <span class="vn2-meta-item"><strong>Mốc:</strong> {html.escape(horizon_or_origin)}</span>
            </div>
            """
        )


def section_header(title: str, subtitle: str | None = None, *, icon: str | None = None) -> None:
    """Consistent section heading with optional business question caption."""
    st.subheader(title, icon=icon)
    if subtitle:
        st.caption(subtitle)


def methodology_info(title: str, bullets: list[str], *, formula: str | None = None, expanded: bool = False) -> None:
    """Reusable methodology & scientific disclosure block."""
    with st.expander(title, icon=":material/menu_book:", expanded=expanded):
        for item in bullets:
            st.markdown(f"- {item}")
        if formula:
            st.code(formula, language="text")


def export_panel(
    title: str,
    description: str,
    scope_label: str,
    file_format: str,
    *,
    payload: bytes,
    file_name: str,
    mime: str,
    key: str,
    button_label: str = "Tải xuống",
) -> None:
    """Enterprise export card with metadata and working Streamlit download button."""
    with st.container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.caption(description)
        st.html(
            f'<div style="display:flex;gap:6px;flex-wrap:wrap;margin:4px 0 8px 0;">'
            f'{pill_html(file_format, "primary")}'
            f'{pill_html(scope_label, "neutral")}'
            f"</div>"
        )
        st.space("stretch")
        st.download_button(
            button_label,
            data=payload,
            file_name=file_name,
            mime=mime,
            key=key,
            icon=":material/download:",
            width="stretch",
        )
