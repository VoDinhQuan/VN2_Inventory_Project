import streamlit as st
from dashboard.services import data
from dashboard.components.common import context,line,bar,table,metric

stamp,scope=context()
include=st.checkbox('Hiển thị thêm Official Test đã công bố — chỉ để hậu kiểm',key='explore_test')
frame=data.select(data.observations(stamp,include_test=include),scope)
st.caption('Doanh số quan sát từ CSV, khác lượng simulator phục vụ và khác nhu cầu tiềm ẩn. Zero được giữ riêng với missing.')
if frame.empty:st.info('Không có quan sát trong phạm vi đang chọn.');st.stop()
for col,label,value,unit in zip(st.columns(3),['Quan sát','Doanh số','Tuần có dữ liệu'],[len(frame),frame.units.sum(),frame.week_start.nunique()],['dòng','đv','tuần']):
    with col:metric(label,value,unit,decimals=0)
weekly=frame.groupby(['week_start','split']).units.sum(min_count=1).reset_index()
line(weekly,'week_start','units','Doanh số quan sát theo tuần','explore_week',color='split')
enriched=frame.merge(data.pairs(stamp),on=['store_id','product_id'],validate='many_to_one')
level=st.selectbox('Cấp tổng hợp',['Cửa hàng','Sản phẩm','Nhóm sản phẩm','Division','Department'],key='explore_level')
column={'Cửa hàng':'store_id','Sản phẩm':'product_id','Nhóm sản phẩm':'product_group','Division':'division','Department':'department'}[level]
top=enriched.groupby(column).units.sum().nlargest(15).reset_index();top[column]=top[column].astype(str)
bar(top,column,'units',f'15 {level.lower()} theo sản lượng','explore_top')
table(frame,'Quan sát đã lọc',500)
st.download_button('Tải toàn bộ dữ liệu đang lọc',frame.to_csv(index=False).encode('utf-8-sig'),'VN2_observations_filtered.csv','text/csv',key='explore_download')
