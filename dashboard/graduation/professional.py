"""Small reusable presentation primitives for the professional six-page shell."""
from __future__ import annotations
import math
from datetime import date
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
import streamlit as st
from dashboard.styles import tokens

COLORS={'primary':tokens.PRIMARY,'navy':tokens.NAVY,'success':tokens.SUCCESS,'warning':tokens.WARNING,
        'danger':tokens.DANGER,'border':tokens.BORDER,'muted':tokens.TEXT_SECONDARY}
STATUS_STYLES={
    'Có nhu cầu chưa đáp ứng':'background-color:#FEE2E2;color:#991B1B',
    'Nguy cơ thiếu theo dự báo':'background-color:#FEF3C7;color:#92400E',
    'Đáp ứng đủ trong tuần':'background-color:#ECFDF5;color:#065F46',
    'Không phát sinh nhu cầu':'background-color:#F1F5F9;color:#475569',
    'Cần bổ sung':'background-color:#EFF6FF;color:#1D4ED8',
    'Chưa cần đặt thêm':'background-color:#F1F5F9;color:#475569'}


def number(value: float, digits: int=0, suffix: str='') -> str:
    if value is None or not math.isfinite(float(value)):return '—'
    return f'{value:,.{digits}f}'.translate(str.maketrans(',.', '.,'))+(f' {suffix}' if suffix else '')


def styles() -> None:
    """Load scoped CSS; native theme controls canvas, type and sidebar contrast."""
    path = Path(__file__).resolve().parents[1] / 'styles/retail.css'
    st.html('<style>' + path.read_text(encoding='utf-8') + '</style>')


def metric(label: str, value: str, *, icon: str, help: str, key: str,
           note: str | None = None) -> None:
    with st.container(key='pro_metric_'+key):
        st.metric(label,value,icon=f':material/{icon}:',help=help)
        if note:
            with st.container(key='ri_metric_note_'+key):
                st.caption(note)


def chart(fig: go.Figure, title: str, key: str, *, x_title: str | None=None,
          y_title: str | None=None, height: int=320, percent: bool=False) -> None:
    """A chart answers one question; no hidden cropping or performance-colored deltas."""
    fig.update_layout(template='plotly_white',paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',height=height,
        font={'family':'Inter, Segoe UI, sans-serif','size':12,'color':'#0F172A'},
        separators=',.',colorway=[tokens.PRIMARY,tokens.DANGER,tokens.SUCCESS,tokens.NAVY,tokens.TEXT_SECONDARY],
        margin={'l':0,'r':8,'t':30,'b':10},legend={'orientation':'h','y':1.12,'x':0,'title_text':'','font_size':11},
        hoverlabel={'bgcolor':'#0F172A','font_color':'#FFFFFF'},hovermode='closest')
    is_pie=bool(fig.data) and fig.data[0].type=='pie'
    replacements={'total_cost':'Chi phí (EUR)','fill_rate':'Mức phục vụ','week_start':'Tuần','units':'Đơn vị','value':'Giá trị','variable':'Nhóm'}
    for trace in fig.data:
        if trace.hovertemplate:
            text=trace.hovertemplate
            for source,target in replacements.items():text=text.replace(source+'=',target+'=')
            trace.hovertemplate=text
        if any(term in (trace.name or '').lower() for term in ['thiếu','chưa đáp ứng']):
            if hasattr(trace,'marker'):trace.marker.color=tokens.DANGER
            if hasattr(trace,'line'):trace.line.color=tokens.DANGER
    if not is_pie:
        fig.update_xaxes(title_text=x_title,showgrid=False,automargin=True)
        fig.update_yaxes(title_text=y_title,gridcolor='#E2E8F0',zerolinecolor='#E2E8F0',automargin=True)
        if fig.data and hasattr(fig.data[0],'x') and fig.data[0].x is not None and len(fig.data[0].x):
            if isinstance(fig.data[0].x[0],(date,np.datetime64)):
                fig.update_xaxes(tickformat='%d/%m/%Y',hoverformat='%d/%m/%Y')
                dates = list(dict.fromkeys(fig.data[0].x))
                if len(dates) <= 12:
                    fig.update_xaxes(tickmode='array',tickvals=dates,tickformat='%d/%m')
        if percent:fig.update_yaxes(tickformat='.0%',range=[0,1])
    with st.container(border=True,key='pro_chart_'+key):
        st.subheader(title)
        st.plotly_chart(fig,width='stretch',key=key,alt=title)


def insights(lines: list[str]) -> None:
    if not lines:return
    with st.container(key='pro_insights'):
        st.markdown(':material/lightbulb: **Nhận định từ dữ liệu**')
        for line in lines[:3]:st.markdown('- '+line)
