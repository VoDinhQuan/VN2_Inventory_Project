from dataclasses import asdict
import pandas as pd
import streamlit as st
from dashboard.services.whatif import compare
from dashboard.services.scenarios import Scenario
from dashboard.components.common import context,table,line,POLICIES
from dashboard.utils.exports import report_zip

stamp,scope=context()
st.info('Kịch bản giả định trên lịch sử, tách khỏi Official Test. Dùng MA26 past-only; không dùng model final đã fit tương lai để dự báo quá khứ.')
st.caption('Bộ lọc cửa hàng/sản phẩm/ngày áp dụng lịch sử đầu vào. Chọn ít nhất 60 tuần liên tục cho evaluation 8 tuần. Model/policy ở sidebar chỉ là tham chiếu, không đổi bộ dự báo MA26 của What-if.')
with st.form('whatif_form'):
    col1,col2,col3=st.columns(3)
    with col1:
        holding=st.number_input('Holding cost (EUR/đv-tuần)',min_value=0.,max_value=100.,value=.2,step=.1,key='whatif_holding')
        shortage=st.number_input('Shortage cost (EUR/đv lost)',min_value=0.,max_value=100.,value=1.,step=.1,key='whatif_shortage')
    with col2:
        lead=st.selectbox('Lead time (tuần)',[1,2,3],index=1,key='whatif_lead')
        coverage=st.number_input('Coverage (tuần)',min_value=0.,max_value=8.,value=3.,step=.5,key='whatif_coverage')
    with col3:
        safety=st.number_input('Safety factor',min_value=0.,max_value=5.,value=0.,step=.25,key='whatif_safety')
        quantile=st.number_input('Quantile thực nghiệm',min_value=.05,max_value=.95,value=.9,step=.05,key='whatif_quantile')
    policy=st.selectbox('Inventory policy',['order_up_to','fixed_wos','safety_stock','projected','quantile'],format_func=lambda x:POLICIES[x],key='whatif_policy')
    weeks=st.selectbox('Số tuần đánh giá lịch sử',[8,13,20],key='whatif_weeks')
    st.caption('Safety factor tác động Safety Stock/Projected; quantile tác động policy phân vị; coverage không dùng ở policy phân vị. MA26 có horizon hằng số; phân vị thực nghiệm từ 26 tuần quá khứ không là ML interval đã calibrated.')
    submitted=st.form_submit_button('Chạy mô phỏng What-if',key='run_whatif',width='stretch')
if submitted:
    parameters=asdict(Scenario(holding,shortage,lead,safety,coverage,quantile,policy))
    with st.spinner('Đang warm-up và mô phỏng hai kịch bản trên lịch sử…'):
        result=compare(stamp,dict(scope),parameters,weeks)
        st.session_state['whatif_result']=result
if 'whatif_result' in st.session_state:
    result=st.session_state.whatif_result
    if result['scope']!=scope:st.info('Bộ lọc đã đổi. Nhấn Chạy mô phỏng để cập nhật kịch bản.')
    else:
        st.success(f"Mô phỏng hoàn tất: {result['candidate']['evaluation_start']} → {result['candidate']['evaluation_end']}.")
        parameters=pd.DataFrame([result['candidate']['config']]).rename(columns={'holding_cost':'holding_rate','shortage_cost':'shortage_rate'})
        table(parameters,'Các tham số đã áp dụng trong lần chạy này')
        table(result['comparison'],'Cơ sở lịch sử và What-if — không phải official score')
        records=result['candidate']['records']
        weekly=records.groupby('Date')[['Holding Cost','Shortage Cost']].sum().reset_index()
        line(weekly,'Date',['Holding Cost','Shortage Cost'],'Chi phí trong kịch bản What-if lịch sử','whatif_cost')
        st.caption('Warm-up 26 tuần từ zero theo rule MA26 với protection L+1. Khi L đổi, state/pipeline warm-up đổi tương thích; không cô lập tác động riêng lead time. Tồn/pipeline cuối kỳ không có salvage charge; không tự tối ưu lại official policy.')
        package=report_zip({'whatif_comparison':result['comparison'],'whatif_path':records},
            {'scope':'historical_what_if_not_official','filter':scope,'scenario':result['candidate']['config'],
             'baseline':result['base']['config'],'evaluation_start':result['candidate']['evaluation_start'],
             'evaluation_end':result['candidate']['evaluation_end'],'warmup_weeks':26,'forecast':'MA26, empirical past-only quantiles'})
        st.download_button('Tải báo cáo What-if riêng',package,'VN2_WHATIF_historical.zip','application/zip',key='whatif_download')
