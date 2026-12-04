"""VN2 Intelligence — six-page Retail Analytics workspace."""
from pathlib import Path
import logging
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
import streamlit as st
from dashboard.services import data
from dashboard.graduation.professional import styles
from dashboard.graduation.views import shared_filters
from dashboard.components.retail import page_header

st.set_page_config(page_title='VN2 Intelligence | Phân tích tồn kho',page_icon=':material/inventory_2:',layout='wide')
styles()
st.logo(str(ROOT/'dashboard/assets/vn2_professional.svg'),size='large',icon_image=str(ROOT/'dashboard/assets/vn2_icon.svg'))
PAGES=[('overview','Tổng quan','dashboard'),('analysis','Phân tích dữ liệu','analytics'),
       ('forecast','Dự báo nhu cầu','timeline'),('compare','So sánh mô hình','compare_arrows'),
       ('inventory','Quản lý tồn kho','inventory_2'),('orders','Đề xuất đặt hàng','shopping_cart')]
with st.sidebar:
    st.caption('RETAIL ANALYTICS · ĐỒ ÁN HTTT')
    with st.popover('Hướng dẫn sử dụng',icon=':material/help:'):
        st.markdown('Chọn cửa hàng, sản phẩm và thời gian. Dự báo và đơn hàng được xem từ kết quả đã lưu. Tồn kho là mô phỏng, không phải kho doanh nghiệp trực tuyến.')
        manual=ROOT/'docs/RETAIL_REDESIGN_GUIDE.md'
        if manual.is_file():st.download_button('Tải hướng dẫn',manual.read_bytes(),'RETAIL_REDESIGN_GUIDE.md',key='professional_manual')
navigation_pages=[st.Page(f'graduation_pages/{key}.py',title=title,icon=f':material/{icon}:',
                         url_path=key,default=i==0) for i,(key,title,icon) in enumerate(PAGES)]
page=st.navigation({'Không gian làm việc':navigation_pages[:1],
                    'Dữ liệu & dự báo':navigation_pages[1:4],
                    'Hoạch định tồn kho':navigation_pages[4:]})
DESCRIPTIONS={'overview':'Theo dõi chi phí và khả năng phục vụ từ các kết quả mô phỏng đã lưu.',
 'analysis':'Hiểu dữ liệu bán hàng, tình trạng còn hàng và đặc điểm danh mục.',
 'forecast':'Xem dự báo ba tuần tới và đánh giá trên doanh số quan sát.',
 'compare':'So sánh riêng độ chính xác, chi phí và mức phục vụ — không có một mục tiêu chung cho tất cả.',
 'inventory':'Theo dõi tồn cuối tuần, hàng đang về và nhu cầu chưa được đáp ứng trong mô phỏng.',
 'orders':'Xem đề xuất đã lưu, giải thích từng quyết định và xuất danh sách đúng mẫu VN2.'}
page_header('Tổng quan hệ thống' if page.url_path in ('', 'overview') else page.title,
            DESCRIPTIONS.get(page.url_path or 'overview',DESCRIPTIONS['overview']))
with st.sidebar:
    with st.container(key='ri_sidebar_note'):
        st.caption(':material/science: Mô phỏng lịch sử VN2 · Không phải kho trực tuyến')
        st.caption('Doanh số quan sát ≠ nhu cầu tiềm ẩn. Bộ lọc chỉ thay đổi phạm vi xem.')
try:
    with st.spinner('Đang mở bộ dữ liệu đã kiểm chứng…'):
        stamp=data.ready()
    if data.catalog(stamp).empty:
        st.info('Chưa có kết quả thực nghiệm. Cần bộ tài sản đã kiểm chứng để sử dụng phần mềm.')
        st.stop()
    st.session_state['db_revision']=stamp
    with st.container(key='pro_filter'):st.session_state['scope']=shared_filters(stamp)
    page.run()
except (OSError,ValueError,sqlite3.Error,KeyError) as error:
    logging.exception('Graduation Edition data error')
    st.error('Không thể đọc đủ dữ liệu. Hãy kiểm tra database và bộ tài sản được bàn giao; không cần huấn luyện lại.')
    with st.expander('Chi tiết lỗi'):st.code(str(error))
with st.container(key='graduation_complete'):
    st.caption('VN2 • Hệ thống hỗ trợ quyết định cho đồ án. Tồn kho và đơn hàng là kết quả mô phỏng.')
