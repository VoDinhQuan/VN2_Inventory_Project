import streamlit as st
from dashboard.services import data
from dashboard.components.common import context,metric,line,table,score_caption

stamp,scope=context()
score_caption(stamp,scope)
pairs=data.select(data.pairs(stamp),scope,None)
cols=st.columns(3)
for col,label,value in zip(cols,['Cửa hàng','Sản phẩm','Cặp Store–Product'],[pairs.store_id.nunique(),pairs.product_id.nunique(),len(pairs)]):
    with col:metric(label,value,help='Số mã/cặp thực tế trong danh mục theo bộ lọc. Không sinh tích Descartes.',decimals=0)
frame=data.score_rows(stamp,scope['run_id'],scope)
if frame.empty:st.info('Không có kết quả trong score window và bộ lọc hiện tại. Mở rộng phạm vi tuần.');st.stop()
summary=data.summarize(frame);comparison=data.comparison(stamp,scope)
selected=comparison.loc[comparison.run_id.eq(scope['run_id'])].iloc[0]
for row in [[('Tổng chi phí',summary['total_cost'],'EUR','Holding + shortage, chỉ trong score window.'),
             ('Holding cost',summary['holding_cost'],'EUR','Tổng chi phí lưu kho trên tồn cuối tuần.'),
             ('Shortage cost',summary['shortage_cost'],'EUR','Tổng chi phí lost sales; không có backorder.')],
            [('Fill rate',summary['fill_rate']*100,'%','Tổng đã phục vụ / tổng demand mô phỏng × 100.'),
             ('Lost sales',summary['lost_sales'],'đv','Tổng đơn vị nhu cầu không được phục vụ trong simulator.'),
             ('Giảm chi phí',selected.cost_reduction*100,'%','(1 − cost / benchmark cost) × 100; cùng SKU và khoảng tuần. Âm nghĩa chi phí cao hơn.')]]:
    for col,(label,value,unit,help) in zip(st.columns(3),row):
        with col:metric(label,value,unit,help,2 if unit=='%' else 1)
weekly=frame.groupby('week_start')[['holding_cost','shortage_cost']].sum().reset_index()
line(weekly,'week_start',['holding_cost','shortage_cost'],'Chi phí theo tuần trong phạm vi đang chọn','overview_cost')
st.caption('Mức cost thấp hơn có thể đi cùng fill rate thấp hơn. Các số liệu này thuộc mô phỏng nghiên cứu đã hoàn tất.')
table(comparison[['experiment_id','model_name','total_cost','fill_rate','cost_reduction']].sort_values('total_cost'),'So sánh chi phí và dịch vụ theo cùng bộ lọc')
