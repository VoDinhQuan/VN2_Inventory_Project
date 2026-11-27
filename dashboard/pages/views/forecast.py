import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.services import data
from dashboard.components.common import context,origin_picker,table,chart,bar

stamp,scope=context()
st.caption('Chọn cửa hàng, sản phẩm và mô hình ở bộ lọc chung. Actual sau forecast origin chỉ để đánh giá hậu nghiệm; không là đầu vào dự báo.')
origin=origin_picker(stamp,scope,'forecast_origin')
pairs=data.select(data.pairs(stamp),scope,None)
options=list(pairs[['store_id','product_id']].itertuples(index=False,name=None))
if not options:st.info('Không có cặp thực tế.');st.stop()
pair=st.selectbox('Chuỗi chi tiết',options,format_func=lambda x:f'Cửa hàng {x[0]} · Sản phẩm {x[1]}',key='forecast_pair')
local={**scope,'store':pair[0],'product':pair[1]}
all_forecasts=data.select(data.forecasts(stamp,scope['run_id']),local,'target_week')
selected=all_forecasts.loc[all_forecasts.forecast_origin.eq(pd.Timestamp(origin))]
if selected.empty:st.info('Bộ lọc ngày không chứa target tuần dự báo. Mở rộng phạm vi.');st.stop()
point=selected.loc[selected['quantile'].eq(-1)]
past=data.select(data.observations(stamp,include_test=True),local)
past=past.loc[past.week_start.le(pd.Timestamp(origin))]
lookback=st.selectbox('Số tuần lịch sử hiển thị',[13,26,52,157],index=2,key='forecast_lookback')
past=past.tail(lookback)
fig=go.Figure()
fig.add_scatter(x=past.week_start,y=past.units,name='Doanh số đã biết',mode='lines')
fig.add_scatter(x=point.target_week,y=point.prediction,name='Dự báo H1–H3',mode='lines+markers')
fig.add_scatter(x=point.target_week,y=point.actual,name='Actual hậu kiểm',mode='lines+markers')
for quantile,g in selected.loc[selected['quantile'].gt(0)].groupby('quantile'):
    fig.add_scatter(x=g.target_week,y=g.prediction,name=f'Phân vị {quantile:g}',mode='lines',line={'dash':'dot'})
fig.update_layout(xaxis_title='Tuần',yaxis_title='Đơn vị / tuần')
chart(fig,'Lịch sử, Actual và dự báo theo origin','forecast_actual')
table(point[['forecast_origin','target_week','horizon','prediction','actual']],'Dự báo H1–H3 đã lưu')
if not selected['quantile'].gt(0).any():st.info('Run này không lưu quantiles riêng. Chọn EXP08 để xem nhánh quantile được lưu; không tạo khoảng dự báo giả.')
st.subheader('Độ chính xác của chuỗi trong phạm vi đang chọn')
table(data.forecast_metrics(all_forecasts),'Metric theo horizon trên các origins đã lưu')
st.caption('MAE/RMSE/Bias theo đơn vị; WAPE là tỷ lệ. Bias = prediction − actual. Target lặp giữa các origins không là mẫu độc lập.')
meta=data.run(stamp,scope['run_id'])
importance=data.csv('results/forecasting/feature_importance.csv')
importance=importance.loc[importance.model.eq(meta['model_name'])].sort_values('importance',ascending=False).head(15)
if importance.empty:st.caption('Baseline không có feature importance dạng cây; xem công thức ở trang Giải thích mô hình.')
else:
    provenance=data.explanation_provenance(meta['model_name'])
    st.caption(f"Importance từ rolling OOF block fit đến {provenance['fit_cutoff']}, mẫu origin {provenance['sample_origin']}; không phải importance của final weights đang dùng cho Official Test.")
    bar(importance,'importance','feature','Feature importance rolling OOF H1 — không phải theo riêng SKU đang chọn','forecast_importance',orientation='h')
