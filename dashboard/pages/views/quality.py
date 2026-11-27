import streamlit as st
import pandas as pd
from dashboard.services import data
from dashboard.components.common import context,metric,table,bar

stamp,scope=context()
frame=data.select(data.observations(stamp),scope)
st.caption('Kiểm tra dữ liệu lịch sử đã nhập; SQL có PK/checks. Flags False chỉ biểu thị nghi ngờ censoring, không đo lượng cầu mất.')
if frame.empty:st.info('Không có lịch sử trong bộ lọc. Chọn tuần trước hoặc bằng Week 0.');st.stop()
stats={'Thiếu sales':int(frame.units.isna().sum()),'Thiếu stock flag':int(frame.in_stock.isna().sum()),
       'Trùng khóa':int(frame.duplicated(['store_id','product_id','week_start']).sum()),'Sales âm':int(frame.units.lt(0).sum()),
       'Zero sales':int(frame.units.eq(0).sum()),'Flag hết hàng':int(frame.in_stock.eq(0).sum())}
for start in [0,3]:
    for col,(label,value) in zip(st.columns(3),list(stats.items())[start:start+3]):
        with col:metric(label,value,'dòng',decimals=0)
contingency=frame.assign(sales_state=frame.units.map(lambda x:'Thiếu' if pd.isna(x) else 'Bằng 0' if x==0 else 'Dương'),
    stock_state=frame.in_stock.map({0:'False — hết hàng',1:'True — còn hàng'}).fillna('Unknown'))
cross=contingency.groupby(['stock_state','sales_state']).size().rename('Số quan sát').reset_index()
bar(cross,'stock_state','Số quan sát','Zero sales và stockout flag không đồng nghĩa','quality_cross',color='sales_state')
table(cross,'Bảng đối chiếu missing, zero và stockout')
st.caption('Một tuần sales=0 và in_stock=True không bị chuyển thành dữ liệu thiếu. Ứng dụng không tự điền missing hoặc xóa outlier.')
if st.button('Kiểm tra checksum nguồn và artifacts',key='validate_sources'):
    with st.spinner('Đang kiểm tra các checksum đã lưu…'):
        st.session_state['source_validation']=(stamp,data.source_checks(stamp))
if 'source_validation' in st.session_state and st.session_state.source_validation[0]==stamp:
    checks=st.session_state.source_validation[1]
    if checks['SHA-256 đúng'].all():st.success(f'Tất cả {len(checks)} checksum khớp registry.')
    else:st.error('Có tệp nguồn/artifact không khớp. Không dùng chúng để ra quyết định mới.')
    table(checks,'Kết quả kiểm tra checksum toàn snapshot')
