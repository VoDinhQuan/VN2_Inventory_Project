import pandas as pd
import streamlit as st
from dashboard.services import data
from dashboard.services.decisions import trace
from dashboard.components.common import context,origin_picker,metric,table
from dashboard.utils.exports import vn2_csv

stamp,scope=context()
st.caption('Đơn mô phỏng đã commit của run đóng băng. Tồn và dự báo lấy tại origin; không sử dụng realized demand tương lai để giải thích đơn.')
origin=origin_picker(stamp,scope,'orders_origin',decision=True)
with st.spinner('Đang dựng và đối chiếu giải thích với submission đã lưu…'):
    full=trace(stamp,scope['run_id'],origin)
selected=data.select(full,scope,None)
if selected.empty:st.info('Không có cặp trong bộ lọc.');st.stop()
for cols,items in [(st.columns(3),[('Tồn tại origin','on_hand'),('Đang vận chuyển','pipeline'),('Dự báo H1','forecast_h1')]),
                   (st.columns(3),[('Tồn dự kiến trước hàng mới','projected_before_receipt'),('Tồn mục tiêu','target_inventory'),('Đề xuất đặt','Orders')])]:
    for col,(label,column) in zip(cols,items):
        with col:metric(label,selected[column].sum(),'đv',help='Tổng trên các cặp đang chọn; toàn bộ là giá trị tại thời điểm quyết định hoặc dự tính.',decimals=1)
risk=int((selected.projected_lead_lost.gt(0)|selected.shortage_risk_units.gt(0)).sum())
if risk:st.warning(f'{risk} cặp có rủi ro thiếu hàng theo forecast/projection. Đây không phải lost sales đã xảy ra.')
else:st.success('Không thấy rủi ro thiếu hàng theo phép chiếu đang dùng; đây không phải bảo đảm service level.')
table(selected[['store_id','product_id','forecast_h1','forecast_h2','forecast_h3','inventory_position',
    'projected_before_receipt','target_inventory','Orders','arrival_week','reason_vi']],'Giải thích đề xuất đặt hàng')
st.caption('Benchmark dùng round gốc và coverage 4; các policy còn lại theo phép ceil đã khóa. Đơn chỉ có Week 1–6. Bộ lọc SKU chỉ áp dụng bảng, không cắt submission.')
orders=full[['store_id','product_id','Orders']].rename(columns={'Orders':'quantity'})
payload=vn2_csv(orders,data.pairs(stamp))
decision=(pd.Timestamp(origin)+pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
st.download_button(f'Tải submission VN2 đầy đủ {len(full)} cặp',payload,f'VN2_{decision}_Order.csv','text/csv',key='orders_download')
