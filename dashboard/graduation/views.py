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
from dashboard.components.retail import section
from dashboard.graduation.professional import chart as render_chart, metric, number, insights, STATUS_STYLES
from dashboard.services import professional as pro
from dashboard.services import data, decisions
from dashboard.services import graduation as service
from dashboard.services import retail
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
    with st.container(key='ri_filter_scope'):
        st.caption('Bộ lọc dùng chung cho 6 trang · '+number(len(choices if product is None else choices.loc[choices.product_id.eq(product)]))+
                   ' cặp thực tế · Lịch sử và tuần chấm điểm được tách riêng trong từng trang.')
    return {'run_id':service.run_id(stamp,'EXP01'),'store':store,'product':product,
            'start':str(period[0]),'end':str(period[1]),'pair_keys':None}


def table(frame: pd.DataFrame, *, key: str | None=None, export: str | None=None, searchable: bool=False,
          best_directions: dict[str, str] | None=None) -> None:
    data_table(frame,title='Dữ liệu chi tiết',labels={**LABELS,'forecast_next':'Dự báo tuần tiếp (đv)','status':'Trạng thái tuần',
        'forecast_error':'Sai số dự báo − thực tế (đv)','method':'Phương pháp',
        'decision_runtime_s':'Tổng thời gian replay (giây)','decision_count':'Số kỳ quyết định',
        'actual':'Thực tế quan sát (đv)','n_pairs':'Cặp có cả actual/forecast','expected_pairs':'Cặp trong bộ lọc'},key=key,export_filename=export,searchable=searchable,
        status_styles=STATUS_STYLES if 'status' in frame.columns else None, best_directions=best_directions)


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
    stamp, scope = context()
    heading, control = st.columns([1.1, 1.4], vertical_alignment='bottom')
    with control:
        meta = model_picker(stamp, 'ra_overview_model')
    rows = data.score_rows(stamp, meta['run_id'], scope)
    stats = data.summarize(rows)
    pairs = data.scoped_pairs(stamp, scope)
    with heading:
        section('Hiệu quả vận hành mô phỏng',
                'Tuần chấm điểm 3–8 giao bộ lọc. Không chọn lại cấu hình từ test.', 'overview')
    cols = st.columns(4)
    values = [number(pairs.store_id.nunique()), number(pairs.product_id.nunique()),
              number(stats['total_cost'], 1, 'EUR') if stats else '—',
              number(stats['fill_rate'] * 100, 1, '%') if stats else '—']
    helps = ['Danh mục cửa hàng phù hợp bộ lọc.', 'Danh mục sản phẩm phù hợp bộ lọc.',
             'Holding Cost (lưu kho) + Shortage Cost (thiếu hàng), chỉ tuần chấm điểm 3–8 giao bộ lọc.',
             'Fill Rate = tổng lượng phục vụ / tổng nhu cầu mô phỏng; không trung bình tỷ lệ từng SKU.']
    for i, (col, label, value) in enumerate(zip(cols, ['Cửa hàng', 'Sản phẩm', 'Chi phí tồn kho', 'Mức độ phục vụ'], values)):
        with col:
            metric(label, value, icon=['store', 'category', 'payments', 'verified'][i],
                   key=f'overview_{i}', help=helps[i],
                   note=['Danh mục theo bộ lọc', 'Danh mục theo bộ lọc', 'Lưu kho + thiếu hàng · EUR', 'Lượng phục vụ / nhu cầu mô phỏng'][i])
    empty(rows, 'Khoảng thời gian này chưa có kết quả mô phỏng được chấm điểm. Chọn thời gian có các tuần kiểm thử đã lưu.')
    st.caption(f"Phạm vi chấm điểm thực tế: {rows.week_start.min():%d/%m/%Y} – {rows.week_start.max():%d/%m/%Y} · {meta['experiment_id']} · {meta['model_name']} + {meta['policy_name']}.")
    board, reduction = pro.benchmark_comparison(service.comparison(stamp, scope), meta['run_id'])
    with st.container(key='ra_saving'):
        tone = 'green' if reduction > 0 else 'red' if reduction < 0 else 'gray'
        st.markdown('**Chênh lệch so với đối chứng** · Tiết kiệm chi phí: :' + tone + '[**' + number(reduction * 100, 2, '%') + '**]')
        if not board.empty:
            reference = board.loc[board.experiment_id.eq('EXP01')].iloc[0]
            gap = (stats['fill_rate'] - reference.fill_rate) * 100
            st.caption('Fill rate: '+number(gap,2)+' điểm % so với Benchmark. Tiết kiệm = 1 − chi phí cấu hình / chi phí Benchmark; giá trị âm là chi phí tăng. Cùng SKU và tuần chấm điểm.')
    weekly = rows.groupby('week_start', as_index=False)[['holding_cost', 'shortage_cost']].sum()
    weekly['total_cost'] = weekly.holding_cost + weekly.shortage_cost
    left, right = st.columns([2, 1])
    with left:
        plot = weekly.rename(columns={'holding_cost': 'Lưu kho', 'shortage_cost': 'Thiếu hàng'})
        render_chart(px.bar(plot, x='week_start', y=['Lưu kho', 'Thiếu hàng'], labels=LABELS),
                     'Chi phí theo tuần', 'ge_cost', x_title='Tuần', y_title='EUR', height=290)
    with right:
        if stats['total_cost'] > 0:
            pie = px.pie(names=['Lưu kho', 'Thiếu hàng'],
                         values=[stats['holding_cost'], stats['shortage_cost']], hole=.67,
                         color_discrete_sequence=['#2563EB', '#DC2626'])
            render_chart(pie, 'Cơ cấu chi phí (EUR)', 'ge_mix', height=290)
        else:
            st.info('Không phát sinh chi phí trong phạm vi này; không có cơ cấu chi phí để vẽ.')
    peak = weekly.loc[weekly.total_cost.idxmax()]
    notes = [f"Tuần {peak.week_start:%d/%m/%Y} có chi phí cao nhất trong phạm vi: {number(peak.total_cost, 1)} EUR."]
    if not board.empty:
        notes.extend(pro.comparison_insights(board)[:2])
    section('Nhu cầu đầu vào & dự báo', 'Doanh số CSV là nhu cầu đầu vào mô phỏng VN2; không phải nhu cầu tiềm ẩn đã được phục hồi.', 'overview_demand')
    left, right = st.columns([2, 1])
    with left:
        horizon = st.selectbox('Horizon đối chiếu', [3, 1, 2], format_func=lambda h:f'H{h} · Sau {h} tuần', key='ri_overview_horizon')
        demand = retail.demand_comparison(stamp, meta['run_id'], scope, horizon)
        if demand.empty:
            st.info('Chưa có actual và dự báo khớp horizon trong khoảng này. Không thay dữ liệu thiếu bằng 0.')
        else:
            fig = go.Figure()
            fig.add_scatter(x=demand.week_start,y=demand.actual,name='Thực tế quan sát',mode='lines+markers',line={'color':'#0F172A','width':2})
            fig.add_scatter(x=demand.week_start,y=demand.prediction,name=f'Dự báo H{horizon}',mode='lines+markers',line={'color':'#2563EB','width':2,'dash':'dash'})
            render_chart(fig,'Thực tế so với dự báo đã lưu','ri_overview_demand',x_title='Tuần đích',y_title='Đơn vị',height=285)
            st.caption(f'Mỗi SKU–tuần chỉ xuất hiện một lần ở H{horizon}. H1/H2 có thể chưa phủ các tuần cuối do chỉ có 6 kỳ ra quyết định; không nối thêm dự báo.')
            if demand.n_pairs.lt(demand.expected_pairs).any():
                st.warning('Một số tuần chưa đủ cặp có cả actual và forecast. Đồ thị chỉ cộng các cặp khớp; xem coverage khi xuất bảng.')
    with right:
        insights(notes)
        st.caption('Các nhận định mô tả kết quả đã lưu. Chi phí thấp hơn có thể đi kèm mức phục vụ thấp hơn.')
    with st.expander('Đối chiếu chi tiết với Official Benchmark',key='ri_reference',on_change='rerun') as reference_panel:
        if reference_panel.open and not board.empty:
            table(board[['experiment_id','model_name','total_cost','fill_rate']],key='ri_reference_table')
            if not demand.empty:table(demand,key='ri_demand_table',export='actual_forecast_coverage.csv')
    section('Danh sách cần chú ý', 'Ưu tiên xem các cặp có chi phí thiếu hàng lớn nhất trong mô phỏng.', 'attention')
    attention = (rows.groupby(['store_id', 'product_id'], as_index=False)
                 .agg(lost_sales=('lost_sales', 'sum'), shortage_cost=('shortage_cost', 'sum'))
                 .sort_values('shortage_cost', ascending=False).head(10))
    table(attention,key='ri_attention',export='shortage_attention.csv')


def analysis() -> None:
    stamp, scope = context()
    history = data.observations_scoped(stamp, scope, include_test=False)
    st.caption('Chỉ dữ liệu lịch sử. Doanh số quan sát không đồng nghĩa nhu cầu thật; cờ hết hàng không xác định lượng cầu mất.')
    empty(history, 'Không có dữ liệu lịch sử trong thời gian này. Hãy chọn các tuần lịch sử.')
    section('Hồ sơ dữ liệu lịch sử', f'{history.week_start.min():%d/%m/%Y} – {history.week_start.max():%d/%m/%Y} · Không gồm Official Test.', 'data_profile')
    known = history.in_stock.dropna()
    summary = [
        ('Cửa hàng', number(history.store_id.nunique()), 'store', 'Số cửa hàng có quan sát trong bộ lọc.'),
        ('Sản phẩm', number(history.product_id.nunique()), 'category', 'Số sản phẩm có quan sát trong bộ lọc.'),
        ('Tổng lượng bán', number(history.units.sum(), 0, 'đv'), 'shopping_bag', 'Tổng doanh số quan sát, không phải nhu cầu tiềm ẩn.'),
        ('Tuần lịch sử', number(history.week_start.nunique()), 'calendar_month', 'Số tuần lịch sử phân biệt trong bộ lọc.'),
        ('Quan sát', number(len(history)), 'table_chart', 'Mỗi dòng là một cặp cửa hàng–sản phẩm trong một tuần.'),
        ('Cặp cửa hàng–sản phẩm', number(len(history[['store_id', 'product_id']].drop_duplicates())), 'link', 'Chỉ đếm cặp thực tế, không lấy tích hai danh mục.'),
        ('Doanh số bằng 0', number(history.units.eq(0).mean() * 100, 1, '%'), 'bar_chart', 'Số quan sát bán bằng 0 / tổng số quan sát.'),
        ('Cờ hết hàng', number((1 - known.astype(bool).mean()) * 100, 1, '%') if len(known) else '—',
         'inventory_2', 'Tỷ lệ In Stock=False trên các cờ đã biết; không biết lượng cầu mất.')
    ]
    for offset in (0, 4):
        for i, (col, item) in enumerate(zip(st.columns(4), summary[offset:offset + 4])):
            label, value, icon, help_text = item
            with col:
                metric(label, value, icon=icon, help=help_text, key=f'analysis_{offset+i}')
    weekly = history.groupby('week_start', as_index=False).units.sum()
    render_chart(px.line(weekly, x='week_start', y='units', labels=LABELS),
                 'Lượng bán quan sát theo tuần', 'ge_sales', x_title='Tuần', y_title='Đơn vị', height=290)
    products, stores = pro.historical_rankings(history)
    a, b = st.columns(2)
    with a:
        fig = px.bar(products, x='units', y='product_id', orientation='h')
        fig.update_yaxes(autorange='reversed')
        render_chart(fig, 'Top 10 sản phẩm theo lượng bán', 'ra_top_products', x_title='Đơn vị', y_title='Sản phẩm')
    with b:
        fig = px.bar(stores, x='units', y='store_id', orientation='h')
        fig.update_yaxes(autorange='reversed')
        render_chart(fig, 'Lượng bán giữa các cửa hàng', 'pro_stores', x_title='Đơn vị', y_title='Cửa hàng')
    insights([f'{number(history.units.eq(0).sum())} / {number(len(history))} quan sát có doanh số bằng 0; không thể kết luận tất cả là hết hàng.'])
    with st.expander('Phân bố lượng bán', key='ra_distribution', on_change='rerun') as distribution:
        if distribution.open:
            render_chart(px.histogram(history, x='units', nbins=30),
                         'Phân bố lượng bán theo quan sát', 'ra_histogram',
                         x_title='Lượng bán (đơn vị / cặp / tuần)', y_title='Số quan sát')
            st.caption('Giữ cả quan sát bằng 0 và giá trị lớn; không loại outlier để làm đẹp phân phối.')
    section('Tra cứu quan sát gốc', 'Tìm theo nội dung bảng, sắp xếp cột và tải CSV từ phạm vi đang xem. Không điền thiếu hoặc loại outlier.', 'lookup')
    with st.expander('Bảng dữ liệu lịch sử', expanded=True):
        table(history, key='pro_history_table', export='historical_sales.csv', searchable=True)
    with st.expander('Chi tiết phân nhóm và chất lượng', key='ge_details', on_change='rerun') as detail:
        if detail.open:
            st.caption('SBC/ABC–XYZ tính trên toàn lịch sử chỉ để mô tả; không dùng như nhãn fit trước cho validation.')
            table(data.select(data.pair_catalog_enriched(stamp), scope, None))
            if st.button('Kiểm tra checksum tài sản', key='ge_checksums'):
                table(data.source_checks(stamp))


def forecast() -> None:
    stamp,scope=context()
    model_col,pair_col=st.columns(2)
    with model_col:meta=model_picker(stamp,'ge_forecast_model')
    scope={**scope,'run_id':meta['run_id']}
    pairs=data.scoped_pairs(stamp,scope)
    options=list(pairs[['store_id','product_id']].itertuples(index=False,name=None))
    if not options:st.info('Không có chuỗi cửa hàng–sản phẩm phù hợp.');st.stop()
    with pair_col:pair=st.selectbox('Chuỗi cần dự báo',options,format_func=lambda x:f'Cửa hàng {x[0]} · Sản phẩm {x[1]}',key='ge_forecast_pair')
    frame=data.forecasts_for_sku(stamp,scope['run_id'],int(pair[0]),int(pair[1]),scope['start'],scope['end'])
    empty(frame,'Chưa có dự báo đã lưu trong khoảng thời gian này. Không tự huấn luyện mới.')
    support=frame.loc[frame['quantile'].eq(-1)].groupby('forecast_origin').horizon.agg(lambda v:set(v)=={1,2,3})
    origins=sorted(pd.DatetimeIndex(support.loc[support].index).strftime('%Y-%m-%d').tolist())
    if not origins:
        st.info('Khoảng thời gian cần chứa đủ ba tuần đích H1–H3 của ít nhất một thời điểm dự báo.');st.stop()
    origin_col,history_col=st.columns(2)
    with origin_col:origin=st.selectbox('Thời điểm dự báo — tuần đã biết',origins,format_func=lambda v:pd.Timestamp(v).strftime('%d/%m/%Y'),key='ge_forecast_origin')
    point=frame.loc[frame.forecast_origin.eq(pd.Timestamp(origin))&frame['quantile'].eq(-1)].sort_values('horizon')
    empty(point)
    with history_col:lookback=st.selectbox('Số tuần lịch sử hiển thị',[13,26,52],index=1,key='pro_lookback')
    section('Dự báo tại thời điểm đã chọn', f'Cửa hàng {pair[0]} · Sản phẩm {pair[1]} · Origin {pd.Timestamp(origin):%d/%m/%Y}. Chỉ đọc forecast artifacts đã lưu.', 'forecast_result')
    for h,col in zip([1,2,3],st.columns(3)):
        row=point.loc[point.horizon.eq(h)]
        with col:metric(f'Dự báo sau {h} tuần',number(row.prediction.iloc[0],2,'đv') if len(row) else '—',
                        icon='timeline',help='Dự báo đã lưu cho chuỗi và origin đang xem; không fit mới.',key=f'h{h}',
                        note=f'Tuần đích {row.target_week.iloc[0]:%d/%m/%Y}' if len(row) else 'Chưa có dự báo')
    st.caption('Dự báo H1–H3 đã lưu. Actual sau thời điểm dự báo chỉ hiển thị để đánh giá hậu nghiệm; bộ lọc thời gian áp dụng cho tuần đích.')
    past=data.observations_scoped(stamp,{**scope,'store':pair[0],'product':pair[1],
                                       'start':data.date_bounds(stamp)[0],'end':origin},include_test=True).tail(lookback)
    fig=go.Figure()
    fig.add_scatter(x=past.week_start,y=past.units,name='Doanh số đã biết',line_color='#0F172A')
    fig.add_scatter(x=point.target_week,y=point.prediction,name='Dự báo',mode='lines+markers',line_color='#2563EB')
    fig.add_scatter(x=point.target_week,y=point.actual,name='Thực tế hậu kiểm',line={'dash':'dot','color':'#0F172A'})
    fig.add_vrect(x0=origin,x1=str(point.target_week.max()),fillcolor='#DBEAFE',opacity=.35,line_width=0,layer='below')
    fig.add_shape(type='line',x0=origin,x1=origin,y0=0,y1=1,yref='paper',line={'color':'#64748B','dash':'dash'})
    left, right = st.columns([2.3, 1])
    with left:
        render_chart(fig,'Lịch sử và dự báo H1–H3','ge_forecast_plot',x_title='Tuần',y_title='Đơn vị',height=350)
    with right:
        with st.container(border=True,key='ri_panel_forecast_metrics'):
            st.subheader('Chất lượng dự báo')
            metrics=service.point_metrics(frame)
            for name in ['MAE','RMSE','WAPE']:
                value=metrics.get(name,float('nan'))
                st.metric(name,number(value*100,1,'%') if name=='WAPE' else number(value,3,'đv'),
                    help={'MAE':'Trung bình độ lớn sai số; cùng đơn vị lượng bán.',
                          'RMSE':'Căn trung bình bình phương sai số; nhạy hơn với sai số lớn.',
                          'WAPE':'Tổng độ lớn sai số / tổng doanh số thực tế; không xác định nếu mẫu số bằng 0.'}[name])
            st.caption('Chuỗi đang xem, toàn bộ origins và tuần đích trong bộ lọc; có các horizon chung actual. Không chỉ ba điểm trên biểu đồ.')
    section('Đọc kết quả dự báo', 'Đường navy: doanh số quan sát. Đường xanh: forecast đã lưu. Vùng xanh: sau origin, chỉ hậu kiểm actual chấm đoạn; không dùng để fit lại.', 'forecast_read')
    display=point[['target_week','horizon','prediction','actual']].copy()
    display['forecast_error']=display.prediction-display.actual;display['method']=meta['model_name']
    table(display,key='pro_forecast_table',export='forecast.csv')
    insights([f'Origin {pd.Timestamp(origin):%d/%m/%Y}: tổng dự báo ba tuần là {number(point.prediction.sum(),2)} đơn vị. Actual sau origin chỉ dùng hậu kiểm.'])


def compare() -> None:
    stamp,scope=context();frame=service.comparison(stamp,scope)
    st.caption('Năm đại diện minh họa kết quả đã lưu; tab đầy đủ giữ cả 16 cấu hình. Chi phí và sai số cùng giao tuần chấm điểm 3–8 và bộ lọc SKU. Đây không phải lựa chọn mô hình mới; nhiều horizon có thể chung một actual.')
    empty(frame,'Không có kết quả chấm điểm trong thời gian đã chọn.')
    section('Các mục tiêu được đánh giá riêng', 'Giá trị tốt nhất của từng chỉ số có thể thuộc các cấu hình khác nhau. Không chọn lại mô hình trên kết quả kiểm thử.', 'compare_objectives')
    reps=frame.loc[frame.experiment_id.isin(service.REPRESENTATIVES)].copy()
    reps['Mô hình']=reps.experiment_id.map(service.REPRESENTATIVES)
    for col,label,value,icon in zip(st.columns(4),['Chi phí thấp nhất','MAE thấp nhất','Phục vụ cao nhất','Cấu hình có kết quả'],
        [number(frame.total_cost.min(),1,'EUR'),number(frame.MAE.min(),3,'đv'),number(frame.fill_rate.max()*100,1,'%'),str(len(frame))],
        ['payments','straighten','verified','layers']):
        with col:metric(label,value,icon=icon,help='Tính trên toàn bộ cấu hình có dữ liệu trong phạm vi lọc, mỗi chỉ số có thể thuộc mô hình khác nhau.',key='compare_'+icon)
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
    insights(pro.comparison_insights(frame))
    section('Bảng đối chiếu thực nghiệm', 'Năm đại diện trên đồ thị; mở tab đầy đủ để xem cả kết quả thuận lợi và bất lợi. Ô xanh chỉ giá trị tốt nhất theo từng cột.', 'comparison_table')
    sort=st.selectbox('Sắp xếp bảng theo',['experiment_id','total_cost','MAE','fill_rate'],
        format_func=lambda c:{'experiment_id':'Mã cấu hình','total_cost':'Chi phí tăng dần','MAE':'MAE tăng dần','fill_rate':'Mức phục vụ giảm dần'}[c],key='pro_compare_sort')
    tabs=st.tabs(['Năm đại diện','Toàn bộ 16 cấu hình'],key='pro_compare_tabs',on_change='rerun')
    directions={'MAE':'min','RMSE':'min','WAPE':'min','total_cost':'min','fill_rate':'max'}
    with tabs[0]:
        if tabs[0].open:table(reps.sort_values(sort,ascending=sort!='fill_rate')[['experiment_id','Mô hình','MAE','RMSE','WAPE','total_cost','fill_rate','cost_reduction']],key='pro_reps',export='representatives.csv',best_directions=directions)
    with tabs[1]:
        if tabs[1].open:
            table(frame.sort_values(sort,ascending=sort!='fill_rate')[['experiment_id','model_name','policy_name','MAE','RMSE','WAPE','total_cost','fill_rate','cost_reduction']],key='pro_all_models',export='all_models.csv',best_directions=directions)
    with st.expander('Đặc điểm phương pháp và thời gian xử lý',key='ra_runtime',on_change='rerun') as runtime:
        if runtime.open:
            st.markdown('Moving Average dễ giải thích nhưng phản ứng chậm khi mức bán đổi. Croston tách lượng bán khác 0 và khoảng cách giữa chúng; không mặc định xử lý được mọi xu hướng. LightGBM/CatBoost học quan hệ từ nhiều chuỗi và feature; độ phức tạp cao hơn không bảo đảm chi phí thấp hơn.')
            timing=pro.replay_runtime()
            if timing.empty:
                st.info('Chưa có artifact thời gian xử lý đã lưu.')
            else:
                table(timing,key='ra_runtime_table',export='replay_runtime.csv')
                st.caption('Tổng thời gian replay trên toàn danh mục, các kỳ quyết định đã lưu; không đổi theo bộ lọc SKU/ngày. Cache forecast dùng chung và thứ tự chạy ảnh hưởng timing. Loại hàng __shared_quantile__; không dùng bảng này để kết luận tốc độ inference độc lập hoặc thời gian huấn luyện.')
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
    stamp, scope = context()
    model_col, week_col = st.columns([1.4, 1])
    with model_col:
        meta = model_picker(stamp, 'ge_inventory_model')
    scope = {**scope, 'run_id': meta['run_id']}
    rows = data.run_results(stamp, scope['run_id'], scope)
    empty(rows)
    weeks = sorted(rows.week_start.dt.strftime('%Y-%m-%d').unique())
    with week_col:
        week = st.selectbox('Snapshot cuối tuần', weeks, index=len(weeks)-1,
                            format_func=lambda v: pd.Timestamp(v).strftime('%d/%m/%Y'), key='ge_inventory_week')
    st.caption('Tồn kho mô phỏng đã lưu, không phải kho doanh nghiệp thời gian thực. Snapshot/chi phí tuần có thể gồm khởi tạo 1–2; so sánh cấu hình ở phần mở rộng chỉ tính tuần chấm điểm 3–8.')
    snapshot = rows.loc[rows.week_start.eq(pd.Timestamp(week))].copy()
    pipeline = data.query('SELECT store_id,product_id,quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=?',
                          (scope['run_id'], week), stamp)
    pipeline = data.select(pipeline, scope, None)
    pending = (pipeline.groupby(['store_id', 'product_id'], as_index=False).quantity.sum()
               if not pipeline.empty else pd.DataFrame(columns=['store_id', 'product_id', 'quantity']))
    snapshot = snapshot.merge(pending, on=['store_id', 'product_id'], how='left', validate='one_to_one')
    snapshot['pipeline'] = snapshot.quantity.fillna(0)
    snapshot = snapshot.merge(pro.forecast_at_snapshot(stamp, scope['run_id'], week),
                              on=['store_id', 'product_id'], how='left', validate='one_to_one')
    snapshot['status'] = pro.inventory_status(snapshot)
    snapshot['total_cost'] = snapshot.holding_cost + snapshot.shortage_cost
    stats = data.summarize(snapshot)
    section('Trạng thái cuối tuần', f'Snapshot {pd.Timestamp(week):%d/%m/%Y} · {meta["experiment_id"]} · Tồn và chi phí là kết quả mô phỏng đã lưu.', 'inventory_snapshot')
    summary = [
        ('Tồn cuối tuần', number(snapshot.end_inventory.sum(), 0, 'đv'), 'inventory_2', 'Tổng on-hand tại snapshot cuối tuần.'),
        ('Hàng đang về', number(snapshot.pipeline.sum(), 0, 'đv'), 'local_shipping', 'Tổng pipeline tại snapshot; chưa tính là tồn đã nhận.'),
        ('Thiếu hàng trong tuần', number(stats['lost_sales'], 0, 'đv'), 'warning', 'Lost sales của tuần này; không chuyển thành backorder.'),
        ('Chi phí tuần', number(stats['total_cost'], 1, 'EUR'), 'payments', 'Lưu kho + thiếu hàng của tuần snapshot.'),
        ('Chi phí lưu kho', number(stats['holding_cost'], 1, 'EUR'), 'warehouse', 'Holding Cost: chi phí phần tồn cuối tuần.'),
        ('Chi phí thiếu hàng', number(stats['shortage_cost'], 1, 'EUR'), 'money_off', 'Shortage Cost: chi phí lượng nhu cầu chưa phục vụ.'),
        ('Mức phục vụ tuần', number(stats['fill_rate'] * 100, 1, '%'), 'verified', 'Fill Rate = tổng served / tổng demand; thiếu mẫu số là chưa xác định.'),
        ('Cặp thiếu hàng', number(snapshot.lost_sales.gt(0).sum()), 'category', 'Số cặp Store–Product có lost sales > 0 trong tuần snapshot.')
    ]
    for offset in (0, 4):
        for i, (col, item) in enumerate(zip(st.columns(4), summary[offset:offset + 4])):
            label, value, icon, help_text = item
            with col:
                metric(label, value, icon=icon, help=help_text, key=f'inventory_{offset+i}')
    trend = rows.groupby('week_start', as_index=False)[['end_inventory', 'lost_sales']].sum()
    trend = trend.rename(columns={'end_inventory': 'Tồn cuối tuần', 'lost_sales': 'Thiếu hàng'})
    section('Luồng hàng & chi phí', 'Đồ thị bao quát các tuần mô phỏng trong bộ lọc; có thể gồm tuần khởi tạo 1–2. Hàng đang về chưa phải tồn có thể bán.', 'inventory_flow')
    a, b = st.columns([1.4, 1])
    weekly = rows.groupby('week_start', as_index=False)[['orders', 'receipts', 'holding_cost', 'shortage_cost']].sum()
    with a:
        render_chart(px.line(trend, x='week_start', y=['Tồn cuối tuần', 'Thiếu hàng'], labels=LABELS),
                     'Diễn biến tồn và thiếu hàng', 'ge_inventory_trend', x_title='Tuần', y_title='Đơn vị', height=280)
    with b:
        cost = weekly.rename(columns={'holding_cost': 'Lưu kho', 'shortage_cost': 'Thiếu hàng'})
        render_chart(px.bar(cost, x='week_start', y=['Lưu kho', 'Thiếu hàng']),
                     'Chi phí lưu kho và thiếu hàng theo tuần', 'ra_inventory_cost', x_title='Tuần', y_title='EUR', height=280)
    a, b = st.columns(2)
    with a:
        flow = weekly.rename(columns={'orders': 'Đặt hàng', 'receipts': 'Nhận hàng'})
        render_chart(px.bar(flow, x='week_start', y=['Đặt hàng', 'Nhận hàng'], barmode='group'),
                     'Hàng đặt và hàng nhận theo tuần', 'pro_receipts', x_title='Tuần', y_title='Đơn vị', height=280)
    ranked = rows.assign(total_cost=rows.holding_cost + rows.shortage_cost)
    ranked = ranked.groupby('product_id', as_index=False).total_cost.sum().nlargest(10, 'total_cost')
    ranked.product_id = ranked.product_id.astype(str)
    fig = px.bar(ranked, x='total_cost', y='product_id', orientation='h')
    fig.update_yaxes(autorange='reversed')
    with b:
        render_chart(fig, 'Top sản phẩm phát sinh chi phí trong khoảng lọc', 'ra_inventory_top',
                     x_title='EUR', y_title='Sản phẩm', height=280)
    insights([f'Tuần {pd.Timestamp(week):%d/%m/%Y}: {number(snapshot.lost_sales.gt(0).sum())} cặp có nhu cầu chưa đáp ứng. Màu đỏ chỉ thiếu đã xảy ra trong mô phỏng; không suy ra xác suất thiếu trong tương lai.',
              'Dự báo trống nghĩa là không có forecast đã lưu tại snapshot; không thay bằng số 0 hoặc gắn nhãn tồn cao khi chưa có ngưỡng nghiệp vụ.'])
    section('Tra cứu tồn kho theo sản phẩm', 'Đỏ: lost sales đã xảy ra. Forecast trống là chưa có artifact tại snapshot, không thay bằng 0.', 'inventory_table')
    table(snapshot[['store_id', 'product_id', 'week_start', 'demand', 'end_inventory', 'pipeline', 'forecast_next',
                    'lost_sales', 'status', 'holding_cost', 'shortage_cost', 'total_cost']],
          key='pro_inventory_table', export='inventory_snapshot.csv', searchable=True)
    with st.expander('So sánh các tổ hợp mô hình và chính sách', key='ra_policy_comparison', on_change='rerun') as policies:
        if policies.open:
            board = service.comparison(stamp, scope)
            if board.empty:
                st.info('Khoảng lọc chưa có tuần chấm điểm để so sánh.')
            else:
                board['combination'] = board.experiment_id + ' · ' + board.policy_name
                render_chart(px.bar(board.sort_values('total_cost'), x='total_cost', y='combination', orientation='h'),
                             'Chi phí từng cấu hình đã lưu', 'ra_policy_cost', x_title='EUR', y_title='Tổ hợp', height=440)
                st.caption('Cùng SKU và tuần chấm điểm 3–8 giao bộ lọc. Khác cả forecast lẫn policy ở nhiều cấu hình, nên không quy toàn bộ chênh lệch cho riêng chính sách.')


def download_orders(full: pd.DataFrame, stamp: data.Revision, prefix: str) -> None:
    """Export the complete stored decision, independently of workbench filters."""
    payload=vn2_csv(full[['store_id','product_id','Orders']],data.pairs(stamp))
    st.caption('CSV VN2 giữ toàn bộ cặp cửa hàng–sản phẩm theo đúng template; bộ lọc chỉ thu gọn bảng xem.')
    st.download_button('Tải đơn hàng CSV chuẩn VN2',payload,'vn2_orders.csv','text/csv',key=f'{prefix}_orders_csv')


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
    section('Quyết định đặt hàng đã lưu', f'Đặt đầu tuần {pd.Timestamp(week):%d/%m/%Y}, dùng thông tin đến {pd.Timestamp(origin):%d/%m/%Y}. Xem và xuất, không gửi đơn thực tế.', prefix+'_order')
    search_col, positive_col = st.columns([2, 1], vertical_alignment='bottom')
    with search_col:
        q=st.text_input('Tìm cửa hàng hoặc sản phẩm',key=prefix+'_search',placeholder='Nhập mã cửa hàng hoặc sản phẩm')
    with positive_col:
        only_positive=st.checkbox('Chỉ hiển thị cặp cần đặt hàng',key=prefix+'_only_positive',
            help='Chỉ lọc bảng xem với lượng đặt đã lưu > 0. CSV VN2 vẫn đủ toàn bộ template.')
    selected=pro.filter_order_candidates(selected,only_positive)
    if q.strip():selected=selected.loc[selected[['store_id','product_id']].astype(str).apply(lambda c:c.str.contains(q.strip(),regex=False)).any(axis=1)]
    if selected.empty:
        st.info('Không tìm thấy cặp khớp từ khóa hoặc điều kiện cần đặt hàng.')
        download_orders(full,stamp,prefix)
        return
    selected=selected.reset_index(drop=True)
    lead=int((pd.Timestamp(selected.arrival_week.iloc[0])-pd.Timestamp(selected.decision_week.iloc[0])).days//7)
    for col,label,value,icon in zip(st.columns(4),['Tổng đề xuất đặt','Cặp cần đặt hàng','Tuần đặt hàng','Thời gian giao'],
        [number(selected.Orders.sum(),0,'đv'),number(selected.Orders.gt(0).sum()),pd.Timestamp(week).strftime('%d/%m/%Y'),number(lead,0,'tuần')],
        ['shopping_cart','inventory_2','calendar_month','local_shipping']):
        with col:metric(label,value,icon=icon,help='Tính trên các cặp phù hợp bộ lọc và tìm kiếm đang xem. Không gửi đơn thực tế.',key=prefix+'_'+icon)
    detail_slot=st.container()
    section('Danh sách đề xuất', 'Chọn một dòng để cập nhật phần giải thích ở trên. Tìm kiếm chỉ lọc bảng; file VN2 luôn giữ đủ danh mục gốc.', prefix+'_order_list')
    shown=selected[['store_id','product_id','on_hand','pipeline','forecast_h1','forecast_h2','forecast_h3','Orders','status']]
    event=data_table(shown,'Danh sách đề xuất — chọn một dòng để giải thích',
        {**LABELS,'status':'Trạng thái theo dự báo'},key=prefix+'_order_table',on_select='rerun',selection_mode='single-row',status_styles=STATUS_STYLES)
    positions=event.selection.rows if event is not None else []
    if positions and not 0<=positions[0]<len(selected):
        st.caption('Danh sách đã đổi theo bộ lọc. Vui lòng chọn lại dòng muốn giải thích.');positions=[]
    if not positions:st.caption('Chưa chọn dòng: đang hiển thị dòng đầu tiên trong danh sách hiện tại.')
    picked=pro.choose_row(selected,positions)
    with detail_slot, st.container(border=True,key='pro_decision_'+prefix):
        st.subheader(f'Giải thích • Cửa hàng {int(picked.store_id)} / Sản phẩm {int(picked.product_id)}')
        st.caption(f"Phương pháp: {meta['model_name']} • Chính sách: {meta['policy_name']} • Mọi số liệu tại origin {origin}.")
        a,b,c=st.columns(3)
        a.metric('Tồn hiện tại',number(picked.on_hand,0,'đv'));b.metric('Hàng đang về',number(picked.pipeline,0,'đv'));c.metric('Mức tồn mục tiêu',number(picked.target_inventory,2,'đv'))
        st.markdown(f"**Lượng đặt đã lưu: {number(picked.Orders)} đv** · Cơ sở tồn kho: {number(picked.inventory_base,2)} đv → Mức mục tiêu: {number(picked.target_inventory,2)} đv.")
        st.caption(f'Dự báo H1: {number(picked.forecast_h1,2)} · H2: {number(picked.forecast_h2,2)} · H3: {number(picked.forecast_h3,2)} đv. Tuần nhận hàng: {pd.Timestamp(picked.arrival_week):%d/%m/%Y}.')
        st.caption('Tồn dự kiến trước hàng mới: '+number(picked.projected_before_receipt,2,'đv')+'. Order-up-to dùng tồn hiện tại + toàn bộ hàng đang về làm cơ sở; không dùng tồn dự kiến thay thế.')
        with st.expander('Công thức và đối chiếu chi tiết'):
            st.info('Công thức chính sách: '+str(picked.policy_formula_vi))
            st.write(picked.reason_vi)
            st.caption('Benchmark làm tròn theo quy tắc gốc; các policy còn lại dùng làm tròn lên. Cảnh báo thiếu chỉ là ước tính, không phải xác nhận nhu cầu mất.')
    if (selected.projected_lead_lost.gt(0)|selected.shortage_risk_units.gt(0)).any():st.warning('Một số sản phẩm có nguy cơ thiếu hàng theo dự báo. Đây là ước tính, không phải nhu cầu mất đã được xác nhận.')
    # VN2 requires ALL real template pairs, even when the visible table is filtered.
    download_orders(full,stamp,prefix)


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
