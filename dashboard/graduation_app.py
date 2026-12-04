"""VN2 Intelligence — six-page Retail Analytics workspace."""
from __future__ import annotations

import logging
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dashboard.components.retail import page_header
from dashboard.graduation.professional import styles
from dashboard.graduation.views import render_notice, shared_filters
from dashboard.services import data

st.set_page_config(
    page_title='VN2 Intelligence | Phân tích tồn kho',
    page_icon=':material/inventory_2:',
    layout='wide',
)
styles()
st.logo(
    str(ROOT / 'dashboard/assets/vn2_professional.svg'),
    size='large',
    icon_image=str(ROOT / 'dashboard/assets/vn2_icon.svg'),
)

PAGES = [
    ('overview', 'Tổng quan', 'dashboard'),
    ('analysis', 'Phân tích dữ liệu', 'analytics'),
    ('forecast', 'Dự báo nhu cầu', 'timeline'),
    ('compare', 'So sánh mô hình', 'compare_arrows'),
    ('inventory', 'Quản lý tồn kho', 'inventory_2'),
    ('orders', 'Đề xuất đặt hàng', 'shopping_cart'),
]
navigation_pages = [
    st.Page(
        f'graduation_pages/{key}.py',
        title=title,
        icon=f':material/{icon}:',
        url_path=key,
        default=i == 0,
    )
    for i, (key, title, icon) in enumerate(PAGES)
]
page = st.navigation(
    {
        'KHÔNG GIAN LÀM VIỆC': navigation_pages[:1],
        'DỮ LIỆU & DỰ BÁO': navigation_pages[1:4],
        'HOẠCH ĐỊNH TỒN KHO': navigation_pages[4:],
    }
)

DESCRIPTIONS = {
    'overview': 'Theo dõi hiệu quả tồn kho và kết quả dự báo trên bộ dữ liệu VN2.',
    'analysis': 'Khám phá danh mục cửa hàng, sản phẩm và nhu cầu lịch sử.',
    'forecast': 'Đối chiếu nhu cầu thực tế và kết quả dự báo theo từng tuần.',
    'compare': 'Đánh giá độ chính xác dự báo và hiệu quả chính sách tồn kho.',
    'inventory': 'Theo dõi tồn kho cuối kỳ, thiếu hàng và chi phí mô phỏng.',
    'orders': 'Tra cứu lượng hàng đề xuất theo mô hình và chính sách đã lưu.',
}
GUIDES = {
    'overview': 'Chọn mô hình ở thanh lọc phía trên để xem chi phí tồn kho, mức phục vụ và so sánh với Official Benchmark trên tuần chấm điểm 3–8.',
    'analysis': 'Dữ liệu chỉ gồm lịch sử quan sát (12/04/2021 – 08/04/2024). Giữ nguyên giá trị 0 và quan sát lớn; In Stock=False không cho biết lượng cầu mất.',
    'forecast': 'Chọn cặp Store–Product, origin và số tuần lịch sử để xem dự báo H1–H3 đã lưu và hậu kiểm với thực tế quan sát.',
    'compare': 'Cost và Fill Rate là hai mục tiêu đánh đổi. Tab đầu hiển thị 5 đại diện; tab thứ hai giữ toàn bộ 16 cấu hình (gồm cả cấu hình bất lợi).',
    'inventory': 'KPI phía trên là snapshot tại tuần đã chọn; chuỗi xu hướng bên dưới bao quát phạm vi lọc đang xem trong mô phỏng lịch sử.',
    'orders': 'Click một dòng trong bảng để cập nhật bảng giải thích bên trên. Nút Tải CSV chuẩn VN2 luôn xuất đầy đủ 599 cặp theo thứ tự template gốc.',
}

active_key = 'overview' if page.url_path in ('', 'overview') else page.url_path
page_title = 'Tổng quan hệ thống' if active_key == 'overview' else page.title
breadcrumb = 'Tổng quan' if active_key == 'overview' else page.title

page_header(
    page_title,
    DESCRIPTIONS.get(active_key, DESCRIPTIONS['overview']),
    breadcrumb=breadcrumb,
    guide_markdown=GUIDES.get(active_key, GUIDES['overview']),
)

with st.sidebar:
    with st.container(key='ri_sidebar_foot'):
        st.html(
            '<div class="ri-sb-meta">'
            '<b>Đồ án tốt nghiệp · v1.1</b>'
            'VN2 Inventory Competition'
            '</div>'
        )
        with st.popover('Hướng dẫn sử dụng', icon=':material/help:'):
            st.markdown(
                'Chọn cửa hàng, sản phẩm, khoảng thời gian và mô hình ở thanh lọc ngang phía trên. '
                'Dự báo và đơn hàng đọc từ kết quả đã lưu; tồn kho là mô phỏng lịch sử VN2.'
            )
            manual = ROOT / 'docs/RETAIL_REDESIGN_GUIDE.md'
            if manual.is_file():
                st.download_button(
                    'Tải tài liệu hướng dẫn',
                    manual.read_bytes(),
                    'RETAIL_REDESIGN_GUIDE.md',
                    key='professional_manual',
                )
        with st.container(key='ri_sidebar_note'):
            st.caption(':material/science: Mô phỏng lịch sử VN2 · Không phải kho trực tuyến')
            st.caption('Doanh số quan sát ≠ nhu cầu tiềm ẩn.')

try:
    with st.spinner('Đang mở bộ dữ liệu đã kiểm chứng…'):
        stamp = data.ready()
    if data.catalog(stamp).empty:
        st.info('Chưa có kết quả thực nghiệm. Cần bộ tài sản đã kiểm chứng để sử dụng phần mềm.')
        st.stop()
    st.session_state['db_revision'] = stamp
    with st.container(key='pro_filter'):
        scope, active_meta = shared_filters(stamp, active_key)
    st.session_state['scope'] = scope
    st.session_state['ri_top_meta'] = active_meta
    render_notice(stamp, scope, active_key, active_meta)
    page.run()
except (OSError, ValueError, sqlite3.Error, KeyError) as error:
    logging.exception('Graduation Edition data error')
    st.error('Không thể đọc đủ dữ liệu. Hãy kiểm tra database và bộ tài sản được bàn giao; không cần huấn luyện lại.')
    with st.expander('Chi tiết lỗi'):
        st.code(str(error))

with st.container(key='graduation_complete'):
    st.caption('VN2 Intelligence · Hệ thống hỗ trợ quyết định tồn kho dựa trên dữ liệu đã kiểm chứng trong SQLite. Không phải số liệu vận hành kho trực tuyến.')
