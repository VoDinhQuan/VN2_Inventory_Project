import pandas as pd
import streamlit as st
from dashboard.services import data
from dashboard.components.common import context,metric,line,table

stamp,scope=context()
st.info('Tồn kho dưới đây là trạng thái mô phỏng đã lưu, không phải số liệu kho doanh nghiệp theo thời gian thực.')
frame=data.select(data.results(stamp),scope);frame=frame.loc[frame.run_id.eq(scope['run_id'])]
if frame.empty:st.info('Không có snapshot mô phỏng trong phạm vi tuần.');st.stop()
dates=sorted(frame.week_start.dt.strftime('%Y-%m-%d').unique().tolist())
week=st.selectbox('Snapshot cuối tuần',dates,index=len(dates)-1,key='inventory_week')
snapshot=frame.loc[frame.week_start.eq(pd.Timestamp(week))]
pipeline=data.query('SELECT * FROM InventoryPipeline WHERE run_id=? AND as_of_week=?',(scope['run_id'],week),stamp)
pipeline=data.select(pipeline,scope,None)
for col,label,value in zip(st.columns(3),['Tồn cuối snapshot','Hàng đang vận chuyển','Inventory position'],
    [snapshot.end_inventory.sum(),pipeline.quantity.sum(),snapshot.end_inventory.sum()+pipeline.quantity.sum()]):
    with col:metric(label,value,'đv',help='Trạng thái cuối tuần của simulator. Position = on-hand + pipeline, không có backlog.',decimals=0)
weekly=frame.groupby('week_start')[['end_inventory','receipts','orders']].sum().reset_index()
line(weekly,'week_start',['end_inventory','receipts','orders'],'Diễn biến tồn, nhận hàng và đơn đặt mô phỏng','inventory_path')
table(snapshot[['store_id','product_id','end_inventory','served','lost_sales','holding_cost','shortage_cost']],'Snapshot tồn kho mô phỏng')
st.subheader('Lịch hàng đang về sau snapshot')
table(pipeline[['store_id','product_id','arrival_week','quantity']],'Pipeline theo ngày nhận hàng')
