"""Small reusable presentation primitives for the professional six-page shell."""
from __future__ import annotations

from datetime import date
from html import escape
import math
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from dashboard.styles import tokens

COLORS = {
    'primary': tokens.PRIMARY,
    'navy': tokens.NAVY,
    'success': tokens.SUCCESS,
    'warning': tokens.WARNING,
    'danger': tokens.DANGER,
    'border': tokens.BORDER,
    'muted': tokens.TEXT_SECONDARY,
}
STATUS_STYLES = {
    'Có nhu cầu chưa đáp ứng': 'background-color:#FEE2E2;color:#991B1B',
    'Nguy cơ thiếu theo dự báo': 'background-color:#FEF3C7;color:#92400E',
    'Đáp ứng đủ trong tuần': 'background-color:#ECFDF5;color:#065F46',
    'Không phát sinh nhu cầu': 'background-color:#F1F5F9;color:#475569',
    'Cần bổ sung': 'background-color:#EFF6FF;color:#1D4ED8',
    'Chưa cần đặt thêm': 'background-color:#F1F5F9;color:#475569',
}


def number(value: float, digits: int = 0, suffix: str = '') -> str:
    if value is None or not math.isfinite(float(value)):
        return '—'
    return f'{value:,.{digits}f}'.translate(str.maketrans(',.', '.,')) + (f' {suffix}' if suffix else '')


def styles() -> None:
    """Load scoped CSS; native theme controls canvas, type and sidebar contrast."""
    path = Path(__file__).resolve().parents[1] / 'styles/retail.css'
    st.html('<style>' + path.read_text(encoding='utf-8') + '</style>')


def metric(
    label: str,
    value: str,
    *,
    icon: str,
    help: str,
    key: str,
    note: str | None = None,
) -> None:
    with st.container(key='pro_metric_' + key):
        st.metric(label, value, icon=f':material/{icon}:', help=help)
        if note:
            with st.container(key='ri_metric_note_' + key):
                st.caption(note)


def chart(
    fig: go.Figure,
    title: str,
    key: str,
    *,
    subtitle: str | None = None,
    badge: str | None = None,
    x_title: str | None = None,
    y_title: str | None = None,
    height: int = 270,
    percent: bool = False,
    shortage_color: str = tokens.DANGER,
    inside_container: bool = True,
    alt: str | None = None,
) -> None:
    """Render styled Plotly chart inside clean Enterprise card shell."""
    fig.update_layout(
        template='plotly_white',
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        height=height,
        font={'family': 'Segoe UI, Arial, sans-serif', 'size': 11.5, 'color': '#475569'},
        separators=',.',
        colorway=[tokens.PRIMARY, '#94A3B8', tokens.SUCCESS, tokens.NAVY, tokens.TEXT_SECONDARY],
        margin={'l': 4, 'r': 8, 't': 28, 'b': 8},
        legend={'orientation': 'h', 'y': 1.13, 'x': 0, 'title_text': '', 'font': {'size': 11, 'color': '#475569'}},
        hoverlabel={'bgcolor': '#0F172A', 'font_color': '#FFFFFF'},
        hovermode='closest',
        bargap=0.32,
    )
    is_pie = bool(fig.data) and fig.data[0].type == 'pie'
    replacements = {
        'total_cost': 'Chi phí (EUR)',
        'fill_rate': 'Mức phục vụ',
        'week_start': 'Tuần',
        'units': 'Đơn vị',
        'value': 'Giá trị',
        'variable': 'Nhóm',
    }
    for trace in fig.data:
        if trace.hovertemplate:
            text = trace.hovertemplate
            for source, target in replacements.items():
                text = text.replace(source + '=', target + '=')
            trace.hovertemplate = text
        if any(term in (trace.name or '').lower() for term in ['thiếu', 'chưa đáp ứng']):
            if hasattr(trace, 'marker'):
                trace.marker.color = shortage_color
            if hasattr(trace, 'line'):
                trace.line.color = shortage_color
        if trace.type == 'bar' and hasattr(trace.marker, 'cornerradius'):
            trace.marker.cornerradius = 3
    if not is_pie:
        fig.update_xaxes(
            title_text=x_title,
            showgrid=False,
            automargin=True,
            tickfont={'size': 11, 'color': '#64748B'},
            linecolor='#E2E8F0',
        )
        fig.update_yaxes(
            title_text=y_title,
            gridcolor='#E2E8F0',
            griddash='dot',
            zerolinecolor='#E2E8F0',
            automargin=True,
            tickfont={'size': 11, 'color': '#64748B'},
        )
        if fig.data and hasattr(fig.data[0], 'x') and fig.data[0].x is not None and len(fig.data[0].x):
            if isinstance(fig.data[0].x[0], (date, np.datetime64)):
                fig.update_xaxes(tickformat='%d/%m/%Y', hoverformat='%d/%m/%Y')
                dates = list(dict.fromkeys(fig.data[0].x))
                if len(dates) <= 12:
                    fig.update_xaxes(tickmode='array', tickvals=dates, tickformat='%d/%m')
        if percent:
            fig.update_yaxes(tickformat='.0%', range=[0, 1])

    def _draw() -> None:
        if title or subtitle or badge:
            badge_html = f'<span class="ri-panel-badge">{escape(badge)}</span>' if badge else ''
            sub_html = f'<p class="ri-panel-sub">{escape(subtitle)}</p>' if subtitle else ''
            st.html(
                '<div class="ri-panel-head">'
                f'<div><div class="ri-panel-title">{escape(title)}</div>{sub_html}</div>'
                f'{badge_html}'
                '</div>'
            )
        description = alt or title or 'Biểu đồ ' + ', '.join(trace.name for trace in fig.data if trace.name)
        st.plotly_chart(fig, width='stretch', key=key, alt=description, config={'displayModeBar': False})

    if inside_container:
        with st.container(key='pro_chart_' + key):
            _draw()
    else:
        _draw()


def _split_line(raw: str) -> tuple[str, str]:
    for sep in (' — ', ': '):
        if sep in raw:
            head, tail = raw.split(sep, 1)
            if len(head) <= 58:
                return head.strip(), tail.strip()
    return raw, ''


def insights(
    lines: list[str] | list[tuple[str, str, str]],
    *,
    title: str = 'Nhận định điều hành',
    subtitle: str = 'Cách đọc kết quả hiện tại',
    key_suffix: str = '',
) -> None:
    if not lines:
        return
    rows_html: list[str] = []
    glyphs = {'blue': 'i', 'green': '✓', 'red': '!'}
    for item in lines[:4]:
        if isinstance(item, tuple):
            head, body, tone = item
        else:
            head, body = _split_line(item)
            tone = 'blue'
        icon_cls = f'ri-kicon {tone}' if tone in ('green', 'red') else 'ri-kicon'
        rows_html.append(
            '<div class="ri-insight-row">'
            f'<span class="{icon_cls}">{glyphs.get(tone, "i")}</span>'
            f'<div><div class="ri-insight-title">{escape(head)}</div>'
            + (f'<div class="ri-insight-body">{escape(body)}</div>' if body else '')
            + '</div></div>'
        )
    container_key = 'pro_insights' + (f'_{key_suffix}' if key_suffix else '')
    with st.container(key=container_key):
        st.html(
            '<div class="ri-panel-head">'
            f'<div><div class="ri-panel-title">{escape(title)}</div>'
            f'<p class="ri-panel-sub">{escape(subtitle)}</p></div>'
            '</div>'
            + ''.join(rows_html)
        )
