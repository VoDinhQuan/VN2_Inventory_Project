"""Retail Inventory Intelligence — VN2. Run with python -m streamlit run dashboard/app.py."""
from pathlib import Path
import logging
import sqlite3
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from dashboard.services import data
from dashboard.components.common import filters

st.set_page_config(page_title='Retail Inventory Intelligence | VN2',page_icon=':material/inventory_2:',layout='wide')
PAGES=[
 ('overview','Tổng quan hệ thống','dashboard'),('explore','Khám phá dữ liệu','table_chart'),
 ('quality','Chất lượng dữ liệu','fact_check'),('demand','Phân tích nhu cầu','bar_chart'),
 ('forecast','Dự báo nhu cầu','timeline'),('inventory','Quản lý tồn kho','inventory_2'),
 ('orders','Đề xuất đặt hàng','shopping_cart'),('policies','Mô phỏng và tối ưu chính sách','tune'),
 ('compare','So sánh mô hình','compare_arrows'),('whatif','Phân tích What-if','science'),
 ('explain','Giải thích mô hình','psychology'),('export','Xuất báo cáo và giới thiệu','description')]
with st.sidebar:
    st.markdown('### Retail Inventory\nIntelligence')
    st.caption('VN2 · HỖ TRỢ QUYẾT ĐỊNH')
pages=[st.Page(f'pages/views/{key}.py',title=title,icon=f':material/{icon}:',url_path=key,
               default=index==0,help=f'{title}: tra cứu dữ liệu và kết quả VN2 có nguồn gốc rõ ràng.') for index,(key,title,icon) in enumerate(PAGES)]
page=st.navigation(pages)
st.caption('RETAIL INVENTORY INTELLIGENCE / VN2')
st.title(page.title)
try:
    with st.spinner('Đang kết nối dữ liệu đã kiểm chứng…'):
        stamp=data.ready()
    scope=filters(stamp)
    st.session_state['db_revision']=stamp;st.session_state['scope']=scope
    with st.spinner('Đang tổng hợp dữ liệu theo bộ lọc…'):
        page.run()
    with st.container(key='page_complete'):
        st.caption('VN2 · Dữ liệu có nguồn · Dự báo và tồn kho mô phỏng phục vụ nghiên cứu.')
except (OSError,sqlite3.Error,ValueError,KeyError,RuntimeError) as error:
    logging.getLogger(__name__).exception('Dashboard operation failed')
    st.error(str(error),title='Không thể hoàn tất thao tác')
    st.caption('Kiểm tra database/artifacts hoặc chọn lại bộ lọc. Ứng dụng không tạo dữ liệu thay thế.')
