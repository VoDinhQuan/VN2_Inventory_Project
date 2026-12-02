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
from dashboard.graduation.professional import chart as render_chart, metric, number, insights, STATUS_STYLES
from dashboard.services import professional as pro
from dashboard.services import data, decisions
from dashboard.services import graduation as service
from dashboard.utils.exports import vn2_csv


def shared_filters(stamp: data.Revision) -> dict:
    """Only store, product and dates are shared across the six pages."""
    pairs=data.pairs(stamp);first,last=data.date_bounds(stamp)
    a,b,c,d=st.columns([1,1,1.8,.6],vertical_alignment='bottom')
    stores=[None]+sorted(pairs.store_id.unique().tolist())
    with a:store=st.selectbox('Cửa hàng',stores,format_func=lambda x:'Tất cả' if x is None else str(x),key='ge_store',persist_state='session')
    choices=pairs if store is None else pairs.loc[pairs.store_id.eq(store)]
    products=[None]+sorted(choices.product_id.unique().tolist())
    if st.session_state.get('ge_product') not in products:st.session_state['ge_product']=None
    with b:product=st.selectbox('Sản phẩm',products,format_func=lambda x:'Tất cả' if x is None else str(x),key='ge_product',persist_state='session')
    with c:period=st.date_input('Thời gian',value=(date.fromisoformat(first),date.fromisoformat(last)),
                              min_value=date.fromisoformat(first),max_value=date.fromisoformat(last),format='DD/MM/YYYY',key='ge_dates',persist_state='session')
    def reset():
        st.session_state['ge_store']=None;st.session_state['ge_product']=None
        st.session_state['ge_dates']=(date.fromisoformat(first),date.fromisoformat(last))
    with d:st.button('Đặt lại',icon=':material/restart_alt:',on_click=reset,key='pro_reset',width='stretch')
    if len(period)!=2:
        st.info('Chọn đủ ngày bắt đầu và kết thúc.');st.stop()
    return {'run_id':service.run_id(stamp,'EXP01'),'store':store,'product':product,
            'start':str(period[0]),'end':str(period[1]),'pair_keys':None}


def table(frame: pd.DataFrame, *, key: str | None=None, export: str | None=None, searchable: bool=False) -> None:
    data_table(frame,title='Dữ liệu chi tiết',labels={**LABELS,'forecast_next':'Dự báo tuần tiếp (đv)','status':'Trạng thái tuần',
        'forecast_error':'Sai số dự báo − actual (đv)','method':'Phương pháp'},key=key,export_filename=export,searchable=searchable,
        status_styles=STATUS_STYLES if 'status' in frame.columns else None)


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
    for i,(col,label,value) in enumerate(zip(cols,['Cửa hàng','Sản phẩm','Chi phí tồn kho','Mức độ phục vụ'],[
        str(pairs.store_id.nunique()),str(pairs.product_id.nunique()),
        number(stats['total_cost'],1,'EUR') if stats else '—',
        number(stats['fill_rate']*100,1,'%') if stats else '—'])):
        with col:metric(label,value,icon=['store','category','payments','verified'][i],key=f'overview_{i}',
                        help=['Số cửa hàng trong danh mục phù hợp bộ lọc.','Số sản phẩm trong danh mục phù hợp bộ lọc.',
                              'Tổng lưu kho + thiếu hàng của đối chứng, chỉ tuần chấm điểm giao với bộ lọc.',
                              'Tổng lượng phục vụ / tổng nhu cầu mô phỏng; không trung bình tỷ lệ từng SKU.'][i])
    empty(rows,'Khoảng thời gian này chưa có kết quả mô phỏng được chấm điểm. Chọn thời gian có các tuần kiểm thử đã lưu.')
    weekly=rows.groupby('week_start',as_index=False)[['holding_cost','shortage_cost']].sum().rename(columns={'holding_cost':'Lưu kho','shortage_cost':'Thiếu hàng'})
    left,right=st.columns([2,1])
    with left:render_chart(px.bar(weekly,x='week_start',y=['Lưu kho','Thiếu hàng'],labels=LABELS),'Chi phí theo tuần','ge_cost',y_title='EUR',x_title='Tuần',height=320)
    with right:
        pie=px.pie(names=['Lưu kho','Thiếu hàng'],values=[stats['holding_cost'],stats['shortage_cost']],hole=.67,
                   color_discrete_sequence=['#2563EB','#D97706'])
        render_chart(pie,'Cơ cấu chi phí (EUR)','ge_mix')
    comparison=service.comparison(stamp,scope)
    insights(pro.comparison_insights(comparison))
    a,b=st.columns([1,1.2])
    with a:
        reps=comparison.loc[comparison.experiment_id.isin(service.REPRESENTATIVES)]
        render_chart(px.scatter(reps,x='total_cost',y='fill_rate',hover_name='experiment_id',labels=LABELS),
                     'Chi phí và mức phục vụ của năm đại diện','pro_overview_tradeoff',x_title='Chi phí (EUR)',y_title='Mức phục vụ',percent=True)
    attention=rows.groupby(['store_id','product_id'],as_index=False).agg(lost_sales=('lost_sales','sum'),total_cost=('shortage_cost','sum')).sort_values('lost_sales',ascending=False).head(10)
    with b:
        st.subheader('Sản phẩm cần chú ý')
        table(attention.rename(columns={'total_cost':'Chi phí thiếu hàng (EUR)'}))


def analysis() -> None:
    stamp,scope=context();history=data.observations_scoped(stamp,scope,include_test=False)
    st.caption('Chỉ dữ liệu lịch sử. Doanh số quan sát không đồng nghĩa nhu cầu thật; cờ hết hàng không xác định lượng cầu mất.')
    empty(history,'Không có dữ liệu lịch sử trong thời gian này. Hãy chọn các tuần lịch sử.')
    a,b,c=st.columns(3)
    a.metric('Quan sát',number(len(history)));b.metric('Doanh số bằng 0',number(history.units.eq(0).mean()*100,1,'%'))
    known=history.in_stock.dropna();c.metric('Cờ còn hàng',number(known.astype(bool).mean()*100,1,'%') if len(known) else 'Chưa biết')
    a,b,c,d=st.columns(4)
    a.metric('Cửa hàng',number(history.store_id.nunique()));b.metric('Sản phẩm',number(history.product_id.nunique()))
    c.metric('Cặp cửa hàng–sản phẩm',number(len(history[['store_id','product_id']].drop_duplicates())))
    d.metric('Tuần lịch sử',number(history.week_start.nunique()))
    st.caption('Cờ hết hàng trên các flags đã biết: '+number((1-known.astype(bool).mean())*100,1,'%') if len(known) else 'Cờ hết hàng: chưa có dữ liệu')
    weekly=history.groupby('week_start',as_index=False).units.sum()
    render_chart(px.line(weekly,x='week_start',y='units',labels=LABELS),'Doanh số quan sát theo tuần','ge_sales',x_title='Tuần',y_title='Đơn vị',height=320)
    a,b=st.columns(2)
    with a:
        distribution=pd.DataFrame({'Trạng thái':['Doanh số bằng 0','Có bán hàng'],'Số quan sát':[int(history.units.eq(0).sum()),int(history.units.gt(0).sum())]})
        render_chart(px.bar(distribution,x='Trạng thái',y='Số quan sát'),'Bao nhiêu tuần có phát sinh bán hàng?','pro_zeros',y_title='Quan sát')
    with b:
        ranked=history.groupby('store_id',as_index=False).units.sum().nlargest(10,'units');ranked.store_id=ranked.store_id.astype(str)
        render_chart(px.bar(ranked,x='store_id',y='units',labels=LABELS),'Mười cửa hàng có sản lượng lớn nhất trong bộ lọc','pro_stores',x_title='Cửa hàng',y_title='Đơn vị')
    insights([f'{number(history.units.eq(0).sum())} / {number(len(history))} quan sát có doanh số bằng 0; không thể kết luận tất cả là hết hàng.'])
    with st.expander('Bảng dữ liệu lịch sử',expanded=False):
        table(history,key='pro_history_table',export='historical_sales.csv',searchable=True)
        st.download_button('Tải lịch sử CSV',history.to_csv(index=False).encode('utf-8-sig'),'historical_sales.csv','text/csv',key='ge_history_csv')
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
    origin=st.selectbox('Thời điểm dự báo — tuần đã biết',origins,format_func=lambda v:pd.Timestamp(v).strftime('%d/%m/%Y'),key='ge_forecast_origin')
    point=frame.loc[frame.forecast_origin.eq(pd.Timestamp(origin))&frame['quantile'].eq(-1)].sort_values('horizon')
    empty(point)
    lookback=st.selectbox('Số tuần lịch sử hiển thị',[13,26,52],index=1,key='pro_lookback')
    for h,col in zip([1,2,3],st.columns(3)):
        row=point.loc[point.horizon.eq(h)]
        with col:metric(f'Dự báo sau {h} tuần',number(row.prediction.iloc[0],2,'đv') if len(row) else '—',
                        icon='timeline',help='Dự báo đã lưu cho chuỗi và origin đang xem; không fit mới.',key=f'h{h}')
    st.caption('Dự báo H1–H3 đã lưu. Actual sau thời điểm dự báo chỉ hiển thị để đánh giá hậu nghiệm; bộ lọc thời gian áp dụng cho tuần đích.')
    metrics=service.point_metrics(frame);cols=st.columns(3)
    for col,name in zip(cols,['MAE','RMSE','WAPE']):
        value=metrics.get(name,float('nan'));col.metric(name,number(value*100,1,'%') if name=='WAPE' else number(value,3,'đv'))
    st.caption('Sai số trên chuỗi và toàn bộ origins đã lưu trong phạm vi lọc; không tính từ chỉ ba điểm đang xem.')
    past=data.observations_scoped(stamp,{**scope,'store':pair[0],'product':pair[1],
                                       'start':data.date_bounds(stamp)[0],'end':origin},include_test=True).tail(lookback)
    fig=go.Figure()
    fig.add_scatter(x=past.week_start,y=past.units,name='Doanh số đã biết',line_color='#0F172A')
    fig.add_scatter(x=point.target_week,y=point.prediction,name='Dự báo',mode='lines+markers',line_color='#2563EB')
    fig.add_scatter(x=point.target_week,y=point.actual,name='Actual hậu nghiệm',line={'dash':'dot','color':'#16A34A'})
    fig.add_vrect(x0=origin,x1=str(point.target_week.max()),fillcolor='#DBEAFE',opacity=.35,line_width=0,layer='below')
    fig.add_shape(type='line',x0=origin,x1=origin,y0=0,y1=1,yref='paper',line={'color':'#64748B','dash':'dash'})
    render_chart(fig,'Lịch sử và dự báo H1–H3','ge_forecast_plot',x_title='Tuần',y_title='Đơn vị',height=350)
    display=point[['target_week','horizon','prediction','actual']].copy()
    display['forecast_error']=display.prediction-display.actual;display['method']=meta['model_name']
    table(display,key='pro_forecast_table',export='forecast.csv')
    insights([f'Origin {pd.Timestamp(origin):%d/%m/%Y}: tổng dự báo ba tuần là {number(point.prediction.sum(),2)} đơn vị. Actual sau origin chỉ dùng hậu kiểm.'])


def compare() -> None:
    stamp,scope=context();frame=service.comparison(stamp,scope)
    st.caption('Năm đại diện được chỉ định để minh họa các phương pháp và chi phí đã công bố, không phải lựa chọn hay tối ưu mô hình mới. Giữ đủ 16 cấu hình, kể cả bất lợi. Chi phí và sai số cùng giao với tuần chấm điểm 3–8 và bộ lọc SKU; nhiều horizons có thể chung actual.')
    empty(frame,'Không có kết quả chấm điểm trong thời gian đã chọn.')
    reps=frame.loc[frame.experiment_id.isin(service.REPRESENTATIVES)].copy()
    reps['Mô hình']=reps.experiment_id.map(service.REPRESENTATIVES)
    for col,label,value,icon in zip(st.columns(4),['Chi phí thấp nhất','MAE thấp nhất','Phục vụ cao nhất','Cấu hình có kết quả'],
        [number(frame.total_cost.min(),1,'EUR'),number(frame.MAE.min(),3,'đv'),number(frame.fill_rate.max()*100,1,'%'),str(len(frame))],
        ['payments','straighten','verified','layers']):
        with col:metric(label,value,icon=icon,help='Tính trên toàn bộ cấu hình có dữ liệu trong phạm vi lọc, mỗi chỉ số có thể thuộc mô hình khác nhau.',key='compare_'+icon)
    insights(pro.comparison_insights(frame))
    sort=st.selectbox('Sắp xếp bảng theo',['experiment_id','total_cost','MAE','fill_rate'],
        format_func=lambda c:{'experiment_id':'Mã cấu hình','total_cost':'Chi phí tăng dần','MAE':'MAE tăng dần','fill_rate':'Mức phục vụ giảm dần'}[c],key='pro_compare_sort')
    tabs=st.tabs(['Năm đại diện','Toàn bộ 16 cấu hình'],key='pro_compare_tabs',on_change='rerun')
    with tabs[0]:
        if tabs[0].open:table(reps.sort_values(sort,ascending=sort!='fill_rate')[['experiment_id','Mô hình','MAE','RMSE','WAPE','total_cost','fill_rate','cost_reduction']],key='pro_reps',export='representatives.csv')
    with tabs[1]:
        if tabs[1].open:
            table(frame.sort_values(sort,ascending=sort!='fill_rate')[['experiment_id','model_name','policy_name','MAE','RMSE','WAPE','total_cost','fill_rate','cost_reduction']],key='pro_all_models',export='all_models.csv')
    a,b=st.columns(2)
    with a:render_chart(px.bar(reps,x='MAE',y='Mô hình',orientation='h'),'Sai số dự báo của năm đại diện','pro_compare_error',x_title='MAE (đơn vị)',height=320)
    with b:render_chart(px.bar(reps,x='total_cost',y='Mô hình',orientation='h'),'Chi phí tồn kho','ge_compare_cost',x_title='EUR',height=320)
    a,b=st.columns(2)
    with a:
        fig=px.bar(reps,x='fill_rate',y='Mô hình',orientation='h');fig.update_xaxes(tickformat='.0%',range=[0,1])
        render_chart(fig,'Mức độ phục vụ','ge_compare_service',x_title='Tỷ lệ đáp ứng',height=320)
    with b:render_chart(px.scatter(frame,x='total_cost',y='fill_rate',hover_name='experiment_id',labels=LABELS),
                       'Chi phí thấp có đi cùng phục vụ cao?','pro_compare_scatter',x_title='Chi phí (EUR)',y_title='Mức phục vụ',percent=True)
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
    week=st.selectbox('Snapshot cuối tuần',weeks,index=len(weeks)-1,format_func=lambda v:pd.Timestamp(v).strftime('%d/%m/%Y'),key='ge_inventory_week')
    snapshot=rows.loc[rows.week_start.eq(pd.Timestamp(week))].copy()
    pipeline=data.query('SELECT store_id,product_id,quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=?',(scope['run_id'],week),stamp)
    pipeline=data.select(pipeline,scope,None)
    pending=pipeline.groupby(['store_id','product_id'],as_index=False).quantity.sum() if not pipeline.empty else pd.DataFrame(columns=['store_id','product_id','quantity'])
    snapshot=snapshot.merge(pending,on=['store_id','product_id'],how='left',validate='one_to_one');snapshot['pipeline']=snapshot.quantity.fillna(0)
    snapshot=snapshot.merge(pro.forecast_at_snapshot(stamp,scope['run_id'],week),on=['store_id','product_id'],how='left',validate='one_to_one')
    snapshot['status']=pro.inventory_status(snapshot)
    cols=st.columns(4)
    for col,label,value in zip(cols,['Tồn cuối tuần','Hàng đang về','Thiếu hàng trong tuần','Chi phí tuần'],[
        number(snapshot.end_inventory.sum(),0,'đv'),number(snapshot.pipeline.sum(),0,'đv'),number(snapshot.lost_sales.sum(),0,'đv'),
        number((snapshot.holding_cost+snapshot.shortage_cost).sum(),1,'EUR')]):col.metric(label,value)
    trend=rows.groupby('week_start',as_index=False)[['end_inventory','lost_sales']].sum().rename(columns={'end_inventory':'Tồn cuối tuần','lost_sales':'Thiếu hàng'})
    render_chart(px.line(trend,x='week_start',y=['Tồn cuối tuần','Thiếu hàng'],labels=LABELS),'Diễn biến tồn và thiếu hàng','ge_inventory_trend',x_title='Tuần',y_title='Đơn vị',height=320)
    a,b=st.columns(2)
    weekly=rows.groupby('week_start',as_index=False)[['orders','receipts','lost_sales']].sum().rename(columns={'orders':'Đặt hàng','receipts':'Nhận hàng','lost_sales':'Chưa đáp ứng'})
    with a:render_chart(px.bar(weekly,x='week_start',y=['Đặt hàng','Nhận hàng'],barmode='group'),'Hàng đặt và hàng nhận theo tuần','pro_receipts',x_title='Tuần',y_title='Đơn vị')
    with b:render_chart(px.bar(weekly,x='week_start',y='Chưa đáp ứng',color_discrete_sequence=['#D97706']),'Nhu cầu chưa đáp ứng theo tuần','pro_lost',x_title='Tuần',y_title='Đơn vị')
    insights([f'Tuần {pd.Timestamp(week):%d/%m/%Y}: {number(snapshot.lost_sales.gt(0).sum())} cặp có nhu cầu chưa đáp ứng. Trạng thái chỉ mô tả tuần mô phỏng này.',
              'Dự báo trống nghĩa là không có forecast đã lưu tại snapshot; không thay dữ liệu thiếu bằng số 0.'])
    table(snapshot[['store_id','product_id','end_inventory','pipeline','forecast_next','lost_sales','status','holding_cost','shortage_cost']],key='pro_inventory_table',export='inventory_snapshot.csv',searchable=True)


def order_detail(stamp: data.Revision, scope: dict, meta: dict, prefix: str='ge') -> None:
    scope={**scope,'run_id':meta['run_id']}
    st.caption('Xem lại đề xuất và quyết định đã lưu; mặc định Moving Average + Order-up-to. Bộ lọc thời gian chọn tuần đặt. Không gửi đơn cho nhà cung cấp.')
    saved=data.query('SELECT DISTINCT decision_week FROM PurchaseOrders WHERE run_id=? AND decision_week BETWEEN ? AND ? ORDER BY decision_week',
                     (scope['run_id'],scope['start'],scope['end']),stamp)
    if saved.empty:
        st.info('Không có quyết định đặt hàng trong thời gian này. Chọn các tuần quyết định đã lưu; What-if lịch sử vẫn có thể sử dụng bên dưới.');return
    week=st.selectbox('Tuần đặt hàng',saved.decision_week.tolist(),format_func=lambda v:pd.Timestamp(v).strftime('%d/%m/%Y'),key=f'{prefix}_order_week')
    origin=(pd.Timestamp(week)-pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    with st.spinner('Đang đối chiếu quyết định với đơn đã lưu…'):full=decisions.trace(stamp,scope['run_id'],origin)
    selected=data.select(full,scope,None)
    if selected.empty:st.info('Không có sản phẩm phù hợp bộ lọc.');return
    selected=selected.copy();selected['status']=pro.order_status(selected)
    q=st.text_input('Tìm cửa hàng hoặc sản phẩm',key=prefix+'_search',placeholder='Nhập mã cửa hàng hoặc sản phẩm')
    if q.strip():selected=selected.loc[selected[['store_id','product_id']].astype(str).apply(lambda c:c.str.contains(q.strip(),regex=False)).any(axis=1)]
    if selected.empty:st.info('Không tìm thấy cặp khớp từ khóa.');return
    selected=selected.reset_index(drop=True)
    lead=int((pd.Timestamp(selected.arrival_week.iloc[0])-pd.Timestamp(selected.decision_week.iloc[0])).days//7)
    for col,label,value,icon in zip(st.columns(4),['Tổng đề xuất đặt','Cặp cần đặt hàng','Tuần đặt hàng','Thời gian giao'],
        [number(selected.Orders.sum(),0,'đv'),number(selected.Orders.gt(0).sum()),pd.Timestamp(week).strftime('%d/%m/%Y'),number(lead,0,'tuần')],
        ['shopping_cart','inventory_2','calendar_month','local_shipping']):
        with col:metric(label,value,icon=icon,help='Tính trên các cặp phù hợp bộ lọc và tìm kiếm đang xem. Không gửi đơn thực tế.',key=prefix+'_'+icon)
    shown=selected[['store_id','product_id','on_hand','pipeline','forecast_h1','forecast_h2','forecast_h3','Orders','status']]
    event=data_table(shown,'Danh sách đề xuất — chọn một dòng để giải thích',
        {**LABELS,'status':'Trạng thái theo dự báo'},key=prefix+'_order_table',on_select='rerun',selection_mode='single-row',status_styles=STATUS_STYLES)
    positions=event.selection.rows if event is not None else []
    if positions and not 0<=positions[0]<len(selected):
        st.caption('Danh sách đã đổi theo bộ lọc. Vui lòng chọn lại dòng muốn giải thích.');positions=[]
    if not positions:st.caption('Chưa chọn dòng: đang hiển thị dòng đầu tiên trong danh sách hiện tại.')
    picked=pro.choose_row(selected,positions)
    with st.container(border=True,key='pro_decision_'+prefix):
        st.subheader(f'Giải thích • Cửa hàng {int(picked.store_id)} / Sản phẩm {int(picked.product_id)}')
        st.caption(f"Phương pháp: {meta['model_name']} • Chính sách: {meta['policy_name']} • Mọi số liệu tại origin {origin}.")
        a,b,c=st.columns(3)
        a.metric('Tồn hiện tại',number(picked.on_hand,0,'đv'));b.metric('Hàng đang về',number(picked.pipeline,0,'đv'));c.metric('Mức tồn mục tiêu',number(picked.target_inventory,2,'đv'))
        st.markdown(f"Cơ sở tồn kho của chính sách: **{number(picked.inventory_base,2)} đv**. Để đạt mức mục tiêu **{number(picked.target_inventory,2)} đv**, sau quy tắc làm tròn của chính sách, lượng đặt đã lưu là **{number(picked.Orders)} đv**.")
        st.caption('Tồn dự kiến trước hàng mới: '+number(picked.projected_before_receipt,2,'đv')+'. Order-up-to dùng tồn hiện tại + toàn bộ hàng đang về làm cơ sở; không dùng tồn dự kiến thay thế.')
        with st.expander('Công thức và đối chiếu chi tiết'):
            st.info('Công thức chính sách: '+str(picked.policy_formula_vi))
            st.write(picked.reason_vi)
            st.caption('Benchmark làm tròn theo quy tắc gốc; các policy còn lại dùng làm tròn lên. Cảnh báo thiếu chỉ là ước tính, không phải xác nhận nhu cầu mất.')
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
