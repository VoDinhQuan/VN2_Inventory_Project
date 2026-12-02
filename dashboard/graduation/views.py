"""Small business views; all forecasting/simulation remains in existing services."""
from __future__ import annotations
from datetime import date
from pathlib import Path
import runpy
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.common import LABELS, context
from dashboard.components.tables import data_table
from dashboard.components.charts import render_chart
from dashboard.services import data, decisions
from dashboard.services import graduation as service
from dashboard.utils.exports import vn2_csv


def shared_filters(stamp: data.Revision) -> dict:
    """Only store, product and dates are shared across the six pages."""
    pairs=data.pairs(stamp);first,last=data.date_bounds(stamp)
    a,b,c=st.columns([1,1,2],vertical_alignment='bottom')
    stores=[None]+sorted(pairs.store_id.unique().tolist())
    with a:store=st.selectbox('Cửa hàng',stores,format_func=lambda x:'Tất cả' if x is None else str(x),key='ge_store',persist_state='session')
    choices=pairs if store is None else pairs.loc[pairs.store_id.eq(store)]
    products=[None]+sorted(choices.product_id.unique().tolist())
    if st.session_state.get('ge_product') not in products:st.session_state['ge_product']=None
    with b:product=st.selectbox('Sản phẩm',products,format_func=lambda x:'Tất cả' if x is None else str(x),key='ge_product',persist_state='session')
    with c:period=st.date_input('Thời gian',value=(date.fromisoformat(first),date.fromisoformat(last)),
                              min_value=date.fromisoformat(first),max_value=date.fromisoformat(last),key='ge_dates',persist_state='session')
    if len(period)!=2:
        st.info('Chọn đủ ngày bắt đầu và kết thúc.');st.stop()
    return {'run_id':service.run_id(stamp,'EXP01'),'store':store,'product':product,
            'start':str(period[0]),'end':str(period[1]),'pair_keys':None}


def table(frame: pd.DataFrame) -> None:
    data_table(frame,title='Dữ liệu chi tiết',labels=LABELS)


def model_picker(stamp: data.Revision, key: str, default: str='EXP02', *, include_all: bool=False) -> dict:
    catalog=data.catalog(stamp)
    if not include_all:catalog=catalog.loc[catalog.experiment_id.isin(service.REPRESENTATIVES)]
    options=catalog.run_id.tolist()
    preferred=service.run_id(stamp,default)
    policies={'order_up_to':'Bù lên mức mục tiêu','official':'Đối chứng VN2','safety_stock':'Tồn kho an toàn',
              'projected':'Tồn dự kiến','quantile':'Theo phân vị','fixed_wos':'Số tuần dự trữ'}
    labels={r.run_id:f'{service.REPRESENTATIVES.get(r.experiment_id,r.model_name)} · {policies.get(r.policy_name,r.policy_name)}'
            +(f' · {r.experiment_id}' if include_all else '') for r in catalog.itertuples()}
    chosen=st.selectbox('Mô hình / chính sách đã lưu',options,index=options.index(preferred),
                        format_func=lambda x:labels[x],key=key,persist_state='session')
    return data.run(stamp,chosen)


def empty(frame: pd.DataFrame, text: str='Không có dữ liệu trong phạm vi đã chọn.') -> None:
    if frame.empty:st.info(text);st.stop()


def overview() -> None:
    stamp,scope=context();rows,stats=service.overview(stamp,scope)
    pairs=data.scoped_pairs(stamp,scope)
    st.caption('Đối chứng Official Benchmark • Chi phí và mức phục vụ chỉ tính giao với tuần chấm điểm 3–8, không phải tồn kho thời gian thực.')
    cols=st.columns(4)
    for col,label,value in zip(cols,['Cửa hàng','Sản phẩm','Chi phí tồn kho','Mức độ phục vụ'],[
        str(pairs.store_id.nunique()),str(pairs.product_id.nunique()),
        f"{stats['total_cost']:,.1f} EUR" if stats else '—',
        f"{stats['fill_rate']:.1%}" if stats and np.isfinite(stats['fill_rate']) else '—']):
        col.metric(label,value)
    empty(rows,'Khoảng thời gian này chưa có kết quả mô phỏng được chấm điểm. Chọn thời gian có các tuần kiểm thử đã lưu.')
    weekly=rows.groupby('week_start',as_index=False)[['holding_cost','shortage_cost']].sum().rename(columns={'holding_cost':'Lưu kho','shortage_cost':'Thiếu hàng'})
    left,right=st.columns([2,1])
    with left:render_chart(px.bar(weekly,x='week_start',y=['Lưu kho','Thiếu hàng'],labels=LABELS),'Chi phí theo tuần','ge_cost',y_title='EUR',x_title='Tuần',height=320)
    with right:
        with st.container(border=True):
            st.markdown('**Cơ cấu chi phí (EUR)**')
            pie=px.pie(names=['Lưu kho','Thiếu hàng'],values=[stats['holding_cost'],stats['shortage_cost']],hole=.65,
                       color_discrete_sequence=['#2563EB','#0F172A'])
            pie.update_layout(height=320,margin={'t':20,'b':20,'l':10,'r':10})
            st.plotly_chart(pie,width='stretch',key='ge_mix',alt='Tỷ trọng chi phí lưu kho và thiếu hàng trong phạm vi chấm điểm')
    st.subheader('Sản phẩm cần chú ý')
    attention=rows.groupby(['store_id','product_id'],as_index=False).agg(lost_sales=('lost_sales','sum'),total_cost=('shortage_cost','sum')).sort_values('lost_sales',ascending=False).head(10)
    table(attention.rename(columns={'total_cost':'Chi phí thiếu hàng (EUR)'}))


def analysis() -> None:
    stamp,scope=context();history=data.observations_scoped(stamp,scope,include_test=False)
    st.caption('Chỉ dữ liệu lịch sử. Doanh số quan sát không đồng nghĩa nhu cầu thật; cờ hết hàng không xác định lượng cầu mất.')
    empty(history,'Không có dữ liệu lịch sử trong thời gian này. Hãy chọn các tuần lịch sử.')
    a,b,c=st.columns(3)
    a.metric('Quan sát',f'{len(history):,}');b.metric('Doanh số bằng 0',f'{history.units.eq(0).mean():.1%}')
    known=history.in_stock.dropna();c.metric('Cờ còn hàng',f'{known.astype(bool).mean():.1%}' if len(known) else 'Chưa biết')
    weekly=history.groupby('week_start',as_index=False).units.sum()
    render_chart(px.line(weekly,x='week_start',y='units',labels=LABELS),'Doanh số quan sát theo tuần','ge_sales',x_title='Tuần',y_title='Đơn vị',height=320)
    with st.expander('Bảng dữ liệu lịch sử',expanded=False):
        table(history);st.download_button('Tải lịch sử CSV',history.to_csv(index=False).encode('utf-8-sig'),'historical_sales.csv','text/csv',key='ge_history_csv')
    with st.expander('Chi tiết phân nhóm và chất lượng',key='ge_details',on_change='rerun') as detail:
        if detail.open:
            st.caption('SBC/ABC–XYZ tính trên toàn lịch sử chỉ để mô tả; không được dùng như nhãn fit trước cho validation.')
            table(data.select(data.pair_catalog_enriched(stamp),scope,None))
            if st.button('Kiểm tra checksum tài sản',key='ge_checksums'):
                checks=data.source_checks(stamp);table(checks)


def forecast() -> None:
    stamp,scope=context();meta=model_picker(stamp,'ge_forecast_model');scope={**scope,'run_id':meta['run_id']}
    pairs=data.scoped_pairs(stamp,scope)
    options=list(pairs[['store_id','product_id']].itertuples(index=False,name=None))
    if not options:st.info('Không có chuỗi cửa hàng–sản phẩm phù hợp.');st.stop()
    pair=st.selectbox('Chuỗi cần dự báo',options,format_func=lambda x:f'Cửa hàng {x[0]} · Sản phẩm {x[1]}',key='ge_forecast_pair')
    frame=data.forecasts_for_sku(stamp,scope['run_id'],*pair,scope['start'],scope['end'])
    empty(frame,'Chưa có dự báo đã lưu trong khoảng thời gian này. Không tự huấn luyện mới.')
    support=frame.loc[frame['quantile'].eq(-1)].groupby('forecast_origin').horizon.agg(lambda v:set(v)=={1,2,3})
    origins=sorted(pd.DatetimeIndex(support.loc[support].index).strftime('%Y-%m-%d').tolist())
    if not origins:
        st.info('Khoảng thời gian cần chứa đủ ba tuần đích H1–H3 của ít nhất một thời điểm dự báo.');st.stop()
    origin=st.selectbox('Thời điểm dự báo — tuần đã biết',origins,key='ge_forecast_origin')
    point=frame.loc[frame.forecast_origin.eq(pd.Timestamp(origin))&frame['quantile'].eq(-1)].sort_values('horizon')
    empty(point)
    st.caption('Dự báo H1–H3 đã lưu. Actual sau thời điểm dự báo chỉ hiển thị để đánh giá hậu nghiệm; bộ lọc thời gian áp dụng cho tuần đích.')
    metrics=service.point_metrics(frame);cols=st.columns(3)
    for col,name in zip(cols,['MAE','RMSE','WAPE']):
        value=metrics.get(name,float('nan'));col.metric(name,f'{value:.1%}' if name=='WAPE' and np.isfinite(value) else f'{value:.3f} đv' if np.isfinite(value) else '—')
    st.caption('Sai số trên chuỗi và toàn bộ origins đã lưu trong phạm vi lọc; không tính từ chỉ ba điểm đang xem.')
    past=data.observations_scoped(stamp,{**scope,'store':pair[0],'product':pair[1],
                                       'start':data.date_bounds(stamp)[0],'end':origin},include_test=True).tail(26)
    fig=go.Figure()
    fig.add_scatter(x=past.week_start,y=past.units,name='Doanh số đã biết',line_color='#0F172A')
    fig.add_scatter(x=point.target_week,y=point.prediction,name='Dự báo',mode='lines+markers',line_color='#2563EB')
    fig.add_scatter(x=point.target_week,y=point.actual,name='Actual hậu nghiệm',line={'dash':'dot','color':'#16A34A'})
    render_chart(fig,'Lịch sử và dự báo H1–H3','ge_forecast_plot',x_title='Tuần',y_title='Đơn vị',height=350)
    table(point[['target_week','horizon','prediction','actual']])


def compare() -> None:
    stamp,scope=context();frame=service.comparison(stamp,scope)
    st.caption('Năm cấu hình đại diện được chỉ định trước theo nhóm phương pháp, không chọn theo thứ hạng hay che kết quả bất lợi. Chi phí và sai số dưới đây cùng phạm vi tuần chấm điểm 3–8 và cùng bộ lọc SKU; nhiều origins/horizons có thể dùng chung actual.')
    empty(frame,'Không có kết quả chấm điểm trong thời gian đã chọn.')
    reps=frame.loc[frame.experiment_id.isin(service.REPRESENTATIVES)].copy()
    reps['Mô hình']=reps.experiment_id.map(service.REPRESENTATIVES)
    columns=['experiment_id','Mô hình','MAE','RMSE','WAPE','total_cost','fill_rate']
    table(reps[columns])
    a,b=st.columns(2)
    with a:render_chart(px.bar(reps,x='Mô hình',y='total_cost'),'Chi phí tồn kho','ge_compare_cost',y_title='EUR',height=330)
    with b:render_chart(px.bar(reps,x='Mô hình',y='fill_rate'),'Mức độ phục vụ','ge_compare_service',y_title='Tỷ lệ phục vụ',height=330)
    st.caption('Chi phí thấp có thể đi kèm phục vụ thấp; bảng này không dùng để chọn lại mô hình bằng Official Test.')
    with st.expander('Toàn bộ cấu hình đã thực nghiệm'):
        table(frame[['experiment_id','model_name','policy_name','MAE','RMSE','WAPE','total_cost','fill_rate']])
        st.download_button('Tải bảng so sánh',frame.to_csv(index=False).encode('utf-8-sig'),'model_comparison.csv','text/csv',key='ge_comparison_csv')
    with st.expander('Giải thích mô hình nâng cao',key='ge_explain',on_change='rerun') as advanced:
        if advanced.open:
            meta=model_picker(stamp,'ge_explain_model','EXP06S')
            st.caption('Feature importance/SHAP mẫu Rolling OOF H1 lịch sử; không phải giải thích trọng số final hay đơn hàng đang xem.')
            importance=data.csv('results/forecasting/feature_importance.csv')
            local=importance.loc[importance.model.eq(meta['model_name'])] if 'model' in importance else pd.DataFrame()
            if local.empty:st.info('Mô hình này chưa có feature importance/SHAP đã lưu.')
            else:
                table(local[['feature','importance','mean_abs_shap']].sort_values('mean_abs_shap',ascending=False).head(15))
                values,keys=data.shap_sample_data(meta['model_name'])
                if not values.empty and not keys.empty:
                    st.caption('Mẫu SHAP thực đã lưu; mã cửa hàng/sản phẩm và thời điểm trong bảng mẫu.')
                    table(keys.head(10));table(values.head(10))


def inventory() -> None:
    stamp,scope=context();meta=model_picker(stamp,'ge_inventory_model');scope={**scope,'run_id':meta['run_id']}
    rows=data.run_results(stamp,scope['run_id'],scope);empty(rows)
    st.caption('Tồn kho mô phỏng từ thực nghiệm đã lưu; không phải kho doanh nghiệp thời gian thực. Snapshot và chi phí tuần dưới đây bao gồm các tuần nằm trong bộ lọc (có thể gồm tuần khởi tạo 1–2).')
    weeks=sorted(rows.week_start.dt.strftime('%Y-%m-%d').unique())
    week=st.selectbox('Snapshot cuối tuần',weeks,index=len(weeks)-1,key='ge_inventory_week')
    snapshot=rows.loc[rows.week_start.eq(pd.Timestamp(week))].copy()
    pipeline=data.query('SELECT store_id,product_id,quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=?',(scope['run_id'],week),stamp)
    pipeline=data.select(pipeline,scope,None)
    pending=pipeline.groupby(['store_id','product_id'],as_index=False).quantity.sum() if not pipeline.empty else pd.DataFrame(columns=['store_id','product_id','quantity'])
    snapshot=snapshot.merge(pending,on=['store_id','product_id'],how='left',validate='one_to_one');snapshot['pipeline']=snapshot.quantity.fillna(0)
    cols=st.columns(4)
    for col,label,value in zip(cols,['Tồn cuối tuần','Hàng đang về','Thiếu hàng trong tuần','Chi phí tuần'],[
        f'{snapshot.end_inventory.sum():,.0f} đv',f'{snapshot.pipeline.sum():,.0f} đv',f'{snapshot.lost_sales.sum():,.0f} đv',
        f'{(snapshot.holding_cost+snapshot.shortage_cost).sum():,.1f} EUR']):col.metric(label,value)
    trend=rows.groupby('week_start',as_index=False)[['end_inventory','lost_sales']].sum().rename(columns={'end_inventory':'Tồn cuối tuần','lost_sales':'Thiếu hàng'})
    render_chart(px.line(trend,x='week_start',y=['Tồn cuối tuần','Thiếu hàng'],labels=LABELS),'Diễn biến tồn và thiếu hàng','ge_inventory_trend',x_title='Tuần',y_title='Đơn vị',height=320)
    table(snapshot[['store_id','product_id','end_inventory','pipeline','lost_sales','holding_cost','shortage_cost']])


def order_detail(stamp: data.Revision, scope: dict, meta: dict, prefix: str='ge') -> None:
    scope={**scope,'run_id':meta['run_id']}
    st.caption('Xem lại đề xuất và quyết định đã lưu; mặc định Moving Average + Order-up-to. Bộ lọc thời gian chọn tuần đặt. Không gửi đơn cho nhà cung cấp.')
    saved=data.query('SELECT DISTINCT decision_week FROM PurchaseOrders WHERE run_id=? AND decision_week BETWEEN ? AND ? ORDER BY decision_week',
                     (scope['run_id'],scope['start'],scope['end']),stamp)
    if saved.empty:
        st.info('Không có quyết định đặt hàng trong thời gian này. Chọn các tuần quyết định đã lưu; What-if lịch sử vẫn có thể sử dụng bên dưới.');return
    week=st.selectbox('Tuần đặt hàng',saved.decision_week.tolist(),key=f'{prefix}_order_week')
    origin=(pd.Timestamp(week)-pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    with st.spinner('Đang đối chiếu quyết định với đơn đã lưu…'):full=decisions.trace(stamp,scope['run_id'],origin)
    selected=data.select(full,scope,None)
    if selected.empty:st.info('Không có sản phẩm phù hợp bộ lọc.');return
    st.info('Công thức chính sách: '+str(selected.policy_formula_vi.iloc[0]))
    st.caption('Inventory Position = tồn tại origin + toàn bộ pipeline. Projected inventory được hiển thị riêng và chỉ dùng làm cơ sở khi công thức policy quy định.')
    table(selected[['store_id','product_id','on_hand','pipeline','forecast_h1','forecast_h2','forecast_h3','projected_before_receipt','inventory_base','target_inventory','Orders','reason_vi']])
    if (selected.projected_lead_lost.gt(0)|selected.shortage_risk_units.gt(0)).any():st.warning('Một số sản phẩm có nguy cơ thiếu hàng theo dự báo. Đây là ước tính, không phải nhu cầu mất đã được xác nhận.')
    # VN2 requires ALL real template pairs, even when the visible table is filtered.
    payload=vn2_csv(full[['store_id','product_id','Orders']],data.pairs(stamp))
    st.caption('CSV VN2 giữ toàn bộ cặp cửa hàng–sản phẩm theo đúng template; bộ lọc chỉ thu gọn bảng xem.')
    st.download_button('Tải đơn hàng CSV chuẩn VN2',payload,'vn2_orders.csv','text/csv',key=f'{prefix}_orders_csv')


def orders() -> None:
    stamp,scope=context();meta=model_picker(stamp,'ge_orders_model','EXP02')
    order_detail(stamp,scope,meta)
    with st.expander('Các chính sách khác đã thực nghiệm',key='ge_policies',on_change='rerun') as policies:
        if policies.open:
            other=model_picker(stamp,'ge_other_policy','EXP07',include_all=True)
            order_detail(stamp,scope,other,prefix='ge_other')
    with st.expander('Mô phỏng What-if trên lịch sử',key='ge_whatif',on_change='rerun') as advanced:
        if advanced.open:
            st.caption('Thử kịch bản riêng trên lịch sử; không sửa đơn, kết quả Official Test hoặc huấn luyện lại mô hình.')
            runpy.run_path(str(Path(__file__).resolve().parents[1]/'pages/views/whatif.py'))
