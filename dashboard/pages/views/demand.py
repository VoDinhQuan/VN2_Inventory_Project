import numpy as np
import streamlit as st
import plotly.express as px
from dashboard.services import data
from dashboard.components.common import context,chart,bar,table,line

stamp,scope=context()
st.caption('Chỉ dữ liệu lịch sử; phân nhóm mô tả fit trên danh mục trong khoảng ngày đang chọn, sau đó lọc SKU để xem. ABC giữ thứ hạng trên danh mục gốc của khoảng ngày, không xếp lại thành A khi chỉ chọn một SKU. Không dùng nhãn này làm feature cho training folds.')
with st.spinner('Đang tính phân nhóm nhu cầu lịch sử…'):
    segments=data.select(data.segments(stamp,scope['start'],scope['end']),scope,None)
if segments.empty:st.info('Không đủ lịch sử trong bộ lọc để phân tích.');st.stop()
pattern=segments.groupby('demand_segment').size().rename('Số chuỗi').reset_index()
left,right=st.columns(2)
with left:bar(pattern,'demand_segment','Số chuỗi','Nhóm nhu cầu gián đoạn','demand_pattern')
with right:
    finite=segments.loc[np.isfinite(segments.adi)&np.isfinite(segments.cv2_positive)]
    chart(px.scatter(finite,x='adi',y='cv2_positive',color='demand_segment',hover_data=['store_id','product_id']),
          'ADI và CV² trên các chuỗi đủ thông tin','demand_adi')
classification=st.selectbox('Phân hạng bổ sung',['abc_segment','xyz_segment'],format_func=lambda x:'ABC theo sản lượng' if x=='abc_segment' else 'XYZ theo biến động',key='demand_class')
counts=segments.groupby(classification).size().rename('Số chuỗi').reset_index()
bar(counts,classification,'Số chuỗi','Phân hạng chuỗi trong danh mục đang lọc','demand_classes')
history=data.select(data.observations(stamp),scope)
weekly=history.groupby('week_start').units.sum().reset_index()
line(weekly,'week_start','units','Xu hướng doanh số lịch sử','demand_trend')
table(segments[['store_id','product_id','total_sales','zero_ratio','adi','cv2_positive','demand_segment','abc_segment','xyz_segment']].sort_values('total_sales',ascending=False),'Thống kê và phân nhóm nhu cầu')
st.caption('ABC dựa trên sản lượng vì không có giá bán. Nhu cầu gián đoạn cần đánh giá cả bias/lost sales; imputation không bảo đảm phục hồi nhu cầu thật.')
