"""ChartCard and unified Plotly chart helpers with Vietnamese formatting."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboard.styles.charts import apply_enterprise_theme
from dashboard.styles.tokens import PALETTE


def render_chart(
    fig: go.Figure,
    title: str,
    key: str,
    *,
    subtitle: str | None = None,
    x_title: str | None = None,
    y_title: str | None = None,
    height: int = 380,
    hovermode: str = "x unified",
    show_legend: bool = True,
    bordered: bool = True,
    caption: str | None = None,
) -> None:
    """Render a Plotly figure inside a consistent enterprise ChartCard."""
    apply_enterprise_theme(
        fig,
        title=None if bordered else title,
        x_title=x_title,
        y_title=y_title,
        height=height,
        hovermode=hovermode,
        show_legend=show_legend,
    )
    if bordered:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            if subtitle:
                st.caption(subtitle)
            st.plotly_chart(
                fig,
                width="stretch",
                key=key,
                alt=title,
                config={"displaylogo": False, "locale": "vi"},
            )
            if caption:
                st.caption(caption)
    else:
        st.plotly_chart(
            fig,
            width="stretch",
            key=key,
            alt=title,
            config={"displaylogo": False, "locale": "vi"},
        )
        if caption:
            st.caption(caption)


def line_chart(
    frame: pd.DataFrame,
    x: str,
    y: str | list[str],
    title: str,
    key: str,
    labels: dict[str, str],
    *,
    subtitle: str | None = None,
    height: int = 360,
    bordered: bool = True,
    **kwargs,
) -> None:
    df = frame.copy()
    local_labels = dict(labels)
    if isinstance(y, list):
        units = "Chi phí (EUR)" if all("EUR" in local_labels.get(c, c) for c in y) else "Đơn vị"
        df = df.rename(columns={c: local_labels.get(c, c) for c in y})
        y_cols: str | list[str] = [local_labels.get(c, c) for c in y]
        local_labels.update(value=units, variable="Chỉ tiêu")
    else:
        y_cols = y
    fig = px.line(df, x=x, y=y_cols, labels=local_labels, color_discrete_sequence=PALETTE, **kwargs)
    fig.update_traces(line={"width": 2.4})
    render_chart(fig, title, key, subtitle=subtitle, height=height, bordered=bordered)


def bar_chart(
    frame: pd.DataFrame,
    x: str,
    y: str,
    title: str,
    key: str,
    labels: dict[str, str],
    *,
    subtitle: str | None = None,
    height: int = 360,
    bordered: bool = True,
    **kwargs,
) -> None:
    fig = px.bar(frame, x=x, y=y, labels=labels, color_discrete_sequence=PALETTE, **kwargs)
    render_chart(fig, title, key, subtitle=subtitle, height=height, hovermode="closest", bordered=bordered)
