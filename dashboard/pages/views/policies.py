import streamlit as st
import plotly.express as px
from dashboard.services import data
from dashboard.services.whatif import grid
from dashboard.components.common import context,table,chart

stamp,scope=context()
st.caption('Bảng phía trên là kết quả policies đã khóa, giao với bộ lọc và score window. Không đổi chúng bằng kết quả Official Test.')
frame=data.comparison(stamp,scope)
if frame.empty:st.info('Không có official result trong bộ lọc tuần.')
else:
    chart(px.scatter(frame,x='fill_rate',y='total_cost',color='policy_name',hover_name='experiment_id',
        labels={'fill_rate':'Fill rate (tỷ lệ)','total_cost':'Chi phí (EUR)','policy_name':'Chính sách'}),
        'Trade-off chi phí và mức độ phục vụ — official results đã lưu','policies_tradeoff')
    table(frame[['experiment_id','model_name','policy_name','total_cost','holding_cost','shortage_cost','fill_rate']],'Chi phí theo model và policy đã khóa')
st.subheader('Thử tập candidate hữu hạn trên lịch sử')
st.caption('MA26 cố định, 8 tuần lịch sử cuối trong phạm vi đã chọn, warm-up 26 tuần tương thích lead time 2. Cùng demand/state/rule warm-up; không train ML, không dùng test. Tối thiểu 60 tuần liên tục.')
if st.button('So sánh 5 candidate trên lịch sử',key='policy_grid'):
    with st.spinner('Đang mô phỏng các candidate lịch sử…'):
        st.session_state['grid_result']=(dict(scope),grid(stamp,scope))
if 'grid_result' in st.session_state:
    saved_scope,result=st.session_state.grid_result
    if saved_scope!=scope:st.info('Bộ lọc đã đổi. Chạy lại tập candidate để xem kết quả tương ứng.')
    else:
        table(result,'Kết quả finite candidate grid — historical only')
        st.caption('Dòng chi phí thấp nhất chỉ tốt nhất trong 5 candidate này, không phải global optimum. Kết quả không thay policy hoặc official artifacts.')
        st.download_button('Tải bảng candidate lịch sử',result.to_csv(index=False).encode('utf-8-sig'),'VN2_historical_candidate_grid.csv','text/csv',key='grid_download')
