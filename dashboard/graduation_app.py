"""VN2 Intelligence — Graduation Edition. The Enterprise entry remains unchanged."""
from pathlib import Path
import logging
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import streamlit as st
from dashboard.services import data
from dashboard.styles.theme import inject_base_styles
from dashboard.graduation.views import shared_filters

st.set_page_config(page_title='VN2 Intelligence • Graduation Edition',page_icon=':material/inventory_2:',layout='wide')
inject_base_styles()
PAGES=[('overview','Tổng quan','dashboard'),('analysis','Phân tích dữ liệu','analytics'),
       ('forecast','Dự báo nhu cầu','timeline'),('compare','So sánh mô hình','compare_arrows'),
       ('inventory','Quản lý tồn kho','inventory_2'),('orders','Đề xuất đặt hàng','shopping_cart')]
with st.sidebar:
    st.markdown('## VN2 Intelligence')
    st.caption('Graduation Edition')
    st.caption('Dữ liệu lịch sử • Dự báo • Mô phỏng')
page=st.navigation([st.Page(f'graduation_pages/{key}.py',title=title,icon=f':material/{icon}:',
                           url_path=key,default=i==0) for i,(key,title,icon) in enumerate(PAGES)])
st.title(page.title)
try:
    stamp=data.ready()
    if data.catalog(stamp).empty:
        st.info('Chưa có kết quả thực nghiệm. Cần bộ tài sản đã kiểm chứng để sử dụng phần mềm.')
        st.stop()
    st.session_state['db_revision']=stamp
    st.session_state['scope']=shared_filters(stamp)
    page.run()
except (OSError,ValueError,sqlite3.Error,KeyError) as error:
    logging.exception('Graduation Edition data error')
    st.error('Không thể đọc đủ dữ liệu. Hãy kiểm tra database và bộ tài sản được bàn giao; không cần huấn luyện lại.')
    with st.expander('Chi tiết lỗi'):st.code(str(error))
with st.container(key='graduation_complete'):
    st.caption('VN2 • Hệ thống hỗ trợ quyết định cho đồ án. Tồn kho và đơn hàng là kết quả mô phỏng.')
