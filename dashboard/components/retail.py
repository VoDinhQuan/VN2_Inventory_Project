"""Native workspace sections shared by the six-page retail application."""
from __future__ import annotations

import streamlit as st


def section(title: str, description: str, key: str) -> None:
    """Introduce a task and its data scope before the supporting panels."""
    with st.container(key='ri_section_' + key):
        st.subheader(title)
        st.caption(description)


def page_header(title: str, description: str) -> None:
    """Keep navigation context, page purpose, and provenance visible together."""
    with st.container(key='ri_topbar'):
        left, right = st.columns([2, 1], vertical_alignment='center')
        with left:
            st.caption('Không gian làm việc  /  ' + title)
        with right:
            st.badge('Dữ liệu nghiên cứu đã lưu', icon=':material/database:', color='blue')
    with st.container(key='ri_header'):
        st.title(title)
        with st.container(key='pro_subtitle'):
            st.caption(description)
