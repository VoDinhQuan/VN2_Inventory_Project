import pandas as pd
import streamlit as st
import plotly.express as px
from dashboard.services import data
from dashboard.components.common import context,table,chart,bar

stamp,scope=context()
st.caption('So sánh tất cả experiment đã khóa trên cùng SKU/tuần. Forecast errors có target Week 1–8; inventory score chỉ Week 3–8, đều giao với bộ lọc ngày.')
frame=data.comparison(stamp,scope)
if frame.empty:st.info('Không có score trong khoảng ngày.');st.stop()
accuracy=[]
for row in frame.itertuples():
    predictions=data.select(data.forecasts(stamp,row.run_id),scope,'target_week')
    predictions=predictions.loc[predictions['quantile'].eq(-1)&predictions.prediction.notna()&predictions.actual.notna()]
    if not predictions.empty:
        error=predictions.prediction-predictions.actual;denom=predictions.actual.sum()
        accuracy.append({'run_id':row.run_id,'MAE':error.abs().mean(),'RMSE':(error.pow(2).mean())**.5,'WAPE':error.abs().sum()/denom if denom else float('nan'),'Bias':error.mean()})
frame=frame.merge(pd.DataFrame(accuracy),on='run_id',how='left') if accuracy else frame
table(frame.drop(columns=['run_id']),'So sánh các mô hình và policies')
bar(frame.sort_values('total_cost'),'experiment_id','total_cost','Chi phí — giữ cả các kết quả kém benchmark','compare_cost')
if 'MAE' in frame:
    chart(px.scatter(frame,x='MAE',y='total_cost',color='policy_name',hover_name='experiment_id',labels={'MAE':'MAE (đv/SKU-tuần)','total_cost':'Chi phí (EUR)'}),
          'Sai số dự báo và chi phí — tương quan mô tả','compare_error')
st.caption('Forecast trùng giữa một số policies; không xem các experiment là mẫu độc lập hoặc diễn giải tương quan như quan hệ nhân quả. Các cấu hình ML thua benchmark vẫn được giữ.')
