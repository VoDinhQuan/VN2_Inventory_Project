"""Small reusable presentation primitives for the professional six-page shell."""
from __future__ import annotations
import math
from datetime import date
import numpy as np
import plotly.graph_objects as go
import streamlit as st

COLORS={'primary':'#2563EB','navy':'#0F172A','success':'#059669','warning':'#D97706',
        'danger':'#DC2626','border':'#E2E8F0','muted':'#64748B'}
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
    st.html('''<style>
    :root{--primary:#2563EB;--text:#0F172A;--muted:#64748B;--border:#E2E8F0}
    html,body{font-family:Inter,"Be Vietnam Pro","Segoe UI",sans-serif}
    .stApp{font-family:Inter,"Be Vietnam Pro","Segoe UI",sans-serif;font-size:14px}
    h1{font-size:30px!important;line-height:1.4!important;letter-spacing:-.6px;color:var(--text)}
    h2,h3{font-size:19px!important;line-height:1.5!important}
    .stMain{background:#F8FAFC;color:var(--text)}
    .stMainBlockContainer{padding-top:1.6rem;max-width:1600px;padding-bottom:2rem}
    [class*="st-key-pro_metric"]{background:#fff;border-radius:12px;padding:16px 18px;border:1px solid #E2E8F0;min-height:112px}
    .st-key-pro_filter{background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:12px 16px;margin:8px 0 18px}
    .st-key-pro_subtitle{color:#64748B;font-size:13px;margin-top:-12px;margin-bottom:12px}
    [class*="st-key-pro_chart"]{background:#fff;border-radius:12px}
    .st-key-pro_insights{background:#EFF6FF;border-left:3px solid #2563EB;padding:12px 18px;border-radius:8px;margin:12px 0}
    .st-key-pro_scope{color:#64748B;font-size:12px}
    .st-key-ra_saving{background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:12px 18px;margin-bottom:12px}
    a[aria-current="page"]{background:#1E3A5F!important;border-radius:8px}
    a[aria-current]:hover{background:#1E293B;border-radius:8px}
    @media(max-width:640px){h1{font-size:27px!important}.stMainBlockContainer{padding:1rem}.st-key-pro_filter{padding:8px}}
    </style>''')


def metric(label: str, value: str, *, icon: str, help: str, key: str) -> None:
    with st.container(key='pro_metric_'+key):
        st.metric(label,value,icon=f':material/{icon}:',help=help)


def chart(fig: go.Figure, title: str, key: str, *, x_title: str | None=None,
          y_title: str | None=None, height: int=320, percent: bool=False) -> None:
    """A chart answers one question; no hidden cropping or performance-colored deltas."""
    fig.update_layout(template='plotly_white',paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',height=height,
        font={'family':'Inter, Segoe UI, sans-serif','size':12,'color':'#0F172A'},
        separators=',.',colorway=['#2563EB','#D97706','#059669','#0F172A','#64748B'],
        margin={'l':12,'r':16,'t':36,'b':30},legend={'orientation':'h','y':1.02,'x':0,'title_text':''},
        hoverlabel={'bgcolor':'#0F172A','font_color':'#FFFFFF'},hovermode='closest')
    is_pie=bool(fig.data) and fig.data[0].type=='pie'
    replacements={'total_cost':'Chi phí (EUR)','fill_rate':'Mức phục vụ','week_start':'Tuần','units':'Đơn vị','value':'Giá trị','variable':'Nhóm'}
    for trace in fig.data:
        if trace.hovertemplate:
            text=trace.hovertemplate
            for source,target in replacements.items():text=text.replace(source+'=',target+'=')
            trace.hovertemplate=text
        if any(term in (trace.name or '').lower() for term in ['thiếu','chưa đáp ứng']):
            if hasattr(trace,'marker'):trace.marker.color='#D97706'
            if hasattr(trace,'line'):trace.line.color='#D97706'
    if not is_pie:
        fig.update_xaxes(title_text=x_title,showgrid=False,automargin=True)
        fig.update_yaxes(title_text=y_title,gridcolor='#E2E8F0',zerolinecolor='#E2E8F0',automargin=True)
        if fig.data and hasattr(fig.data[0],'x') and fig.data[0].x is not None and len(fig.data[0].x):
            if isinstance(fig.data[0].x[0],(date,np.datetime64)):
                fig.update_xaxes(tickformat='%d/%m/%Y',hoverformat='%d/%m/%Y')
        if percent:fig.update_yaxes(tickformat='.0%',range=[0,1])
    with st.container(border=True,key='pro_chart_'+key):
        st.markdown('**'+title+'**')
        st.plotly_chart(fig,width='stretch',key=key,alt=title)


def insights(lines: list[str]) -> None:
    if not lines:return
    with st.container(key='pro_insights'):
        st.markdown('**Điểm đáng chú ý trong phạm vi đang xem**')
        for line in lines[:3]:st.markdown('• '+line)
