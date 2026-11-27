"""Native Streamlit layout, common filters and consistent Plotly presentation."""
from datetime import date
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from dashboard.services import data
from dashboard.styles.tokens import PALETTE,NAVY

LABELS={'store_id':'Cửa hàng','product_id':'Sản phẩm','week_start':'Tuần','units':'Doanh số quan sát (đv)',
 'MAE':'MAE (đv)','RMSE':'RMSE (đv)','Bias':'Bias (đv)','WAPE':'WAPE (tỷ lệ)','n':'Số dự báo hợp lệ',
 'Date':'Tuần','Holding Cost':'Lưu kho (EUR)','Shortage Cost':'Thiếu hàng (EUR)','policy':'Chính sách',
 'lead_time':'Lead time (tuần)','holding_cost_rate':'Mức lưu kho','shortage_cost_rate':'Mức thiếu hàng',
 'holding_rate':'Holding (EUR/đv-tuần)','shortage_rate':'Shortage (EUR/đv lost)',
 'stock_state':'Trạng thái cờ kho','sales_state':'Trạng thái doanh số','store_format':'Định dạng cửa hàng',
 'product_group':'Nhóm sản phẩm','division':'Division (mã)','department':'Department (mã)',
 'in_stock':'Cờ còn hàng','split':'Phân vùng','experiment_id':'Thực nghiệm','model_name':'Mô hình','policy_name':'Chính sách',
 'total_cost':'Tổng chi phí (EUR)','holding_cost':'Lưu kho (EUR)','shortage_cost':'Thiếu hàng (EUR)',
 'fill_rate':'Fill rate (tỷ lệ)','lost_sales':'Mất bán hàng (đv)','cost_reduction':'Giảm chi phí (tỷ lệ)',
 'average_inventory':'Tồn bình quân (đv/SKU-tuần)','forecast_origin':'Tuần biết gần nhất','target_week':'Tuần đích',
 'prediction':'Dự báo (đv)','actual':'Doanh số thực tế (đv)','horizon':'Horizon','quantile':'Phân vị',
 'end_inventory':'Tồn cuối (đv)','orders':'Đơn đặt (đv)','receipts':'Nhận hàng (đv)','served':'Đã phục vụ (đv)',
 'demand':'Nhu cầu mô phỏng (đv)','on_hand':'Tồn tại origin (đv)','pipeline':'Đang vận chuyển (đv)',
 'inventory_position':'Inventory position (đv)','forecast_h1':'Dự báo H1','forecast_h2':'Dự báo H2','forecast_h3':'Dự báo H3',
 'projected_before_receipt':'Tồn dự kiến trước hàng mới (đv)','projected_lead_lost':'Mất bán dự kiến qua lead time (đv)',
 'target_inventory':'Tồn mục tiêu (đv)','inventory_base':'Tồn cơ sở (đv)','Orders':'Đề xuất đặt (đv)',
 'reason_vi':'Giải thích','shortage_risk_units':'Thiếu hụt dự kiến H3 (đv)','arrival_week':'Tuần nhận hàng',
 'demand_segment':'Nhóm nhu cầu','total_sales':'Sản lượng (đv)','zero_ratio':'Tỷ lệ zero','abc_segment':'ABC sản lượng',
 'xyz_segment':'XYZ','adi':'ADI (tuần/lần)','cv2_positive':'CV² dương','feature':'Đặc trưng','importance':'Độ quan trọng',
 'mean_abs_shap':'SHAP tuyệt đối trung bình','coverage':'Coverage (tuần)','safety_factor':'Hệ số an toàn','terminal_pipeline':'Pipeline cuối kỳ (đv)'}
POLICIES={'official':'Benchmark chính thức','fixed_wos':'Weeks of supply cố định','order_up_to':'Order-up-to',
          'safety_stock':'Tồn kho an toàn','projected':'Tồn kho dự kiến','quantile':'Theo phân vị'}


def number(value: float, decimals: int=1) -> str:
    if value is None or not np.isfinite(value):return 'Không xác định'
    return f'{value:,.{decimals}f}'.replace(',','_').replace('.',',').replace('_','.')


def metric(label: str, value: float, unit: str='', help: str='', decimals: int=1) -> None:
    st.metric(label,number(value,decimals)+(f' {unit}' if unit else ''),help=help,border=True)


def table(frame: pd.DataFrame, title: str, limit: int=600) -> None:
    if frame.empty:
        st.info('Không có dữ liệu phù hợp với bộ lọc hiện tại.');return
    display=frame.head(limit).copy()
    for col in display:
        if pd.api.types.is_datetime64_any_dtype(display[col]):display[col]=display[col].dt.strftime('%d/%m/%Y')
    st.dataframe(display.rename(columns=LABELS),hide_index=True,width='stretch',alt=title)
    if len(frame)>limit:st.caption(f'Đang xem {limit} / {len(frame):,} dòng; file tải xuống chứa đủ phạm vi đã chọn.')


def chart(fig, title: str, key: str) -> None:
    fig.update_layout(title=title,template='plotly_white',font={'family':'Arial, sans-serif','color':NAVY},
        colorway=PALETTE,margin={'l':20,'r':20,'t':65,'b':35},legend_title_text='',hovermode='closest',height=390)
    if fig.data and fig.data[0].x is not None and len(fig.data[0].x):
        if isinstance(fig.data[0].x[0],(date,pd.Timestamp,np.datetime64)):fig.update_xaxes(tickformat='%d/%m/%Y')
    st.plotly_chart(fig,width='stretch',key=key,alt=title,config={'displaylogo':False,'locale':'vi'})


def line(frame: pd.DataFrame, x: str, y: str | list[str], title: str, key: str, **kwargs) -> None:
    labels=dict(LABELS)
    if isinstance(y,list):
        units='Chi phí (EUR)' if all('EUR' in LABELS.get(c,c) for c in y) else 'Đơn vị'
        frame=frame.rename(columns={c:LABELS.get(c,c) for c in y})
        y=[LABELS.get(c,c) for c in y]
        labels.update(value=units,variable='Chỉ tiêu')
    chart(px.line(frame,x=x,y=y,labels=labels,color_discrete_sequence=PALETTE,**kwargs),title,key)


def bar(frame: pd.DataFrame, x: str, y: str, title: str, key: str, **kwargs) -> None:
    chart(px.bar(frame,x=x,y=y,labels=LABELS,color_discrete_sequence=PALETTE,**kwargs),title,key)


def filters(stamp: data.Revision) -> dict:
    cat=data.catalog(stamp);pairs=data.pairs(stamp)
    labels={r.run_id:f'{r.experiment_id} · {r.model_name} · {POLICIES.get(r.policy_name,r.policy_name)}' for r in cat.itertuples()}
    with st.sidebar:
        st.caption('BỘ LỌC DÙNG CHUNG')
        selected=st.selectbox('Mô hình / chính sách',cat.run_id.tolist(),format_func=lambda x:labels[x],key='scope_run',persist_state='session')
        store=st.selectbox('Cửa hàng',[None]+sorted(pairs.store_id.unique().tolist()),
                           format_func=lambda x:'Tất cả cửa hàng' if x is None else f'Cửa hàng {x}',key='scope_store',persist_state='session')
        products=pairs if store is None else pairs.loc[pairs.store_id.eq(store)]
        options=[None]+sorted(products.product_id.unique().tolist())
        if st.session_state.get('scope_product') not in options:st.session_state['scope_product']=None
        product=st.selectbox('Sản phẩm',options,format_func=lambda x:'Tất cả sản phẩm' if x is None else f'Sản phẩm {x}',key='scope_product',persist_state='session')
        bounds=data.query('SELECT MIN(week_start) AS first,MAX(week_start) AS last FROM WeeklySales',(),stamp).iloc[0]
        period=st.date_input('Phạm vi tuần',value=(date.fromisoformat(bounds['first']),date.fromisoformat(bounds['last'])),
            min_value=date.fromisoformat(bounds['first']),max_value=date.fromisoformat(bounds['last']),key='scope_dates',
            help='Lọc các tuần trong khoảng này. Chi phí tiếp tục giới hạn theo score window của run; phân tích nhu cầu chỉ dùng lịch sử.',persist_state='session')
        if len(period)!=2:st.info('Chọn đủ ngày bắt đầu và kết thúc.');st.stop()
        st.caption('Dữ liệu nghiên cứu VN2 · Không phải tồn kho doanh nghiệp thời gian thực.')
    return {'run_id':selected,'store':store,'product':product,'start':str(period[0]),'end':str(period[1])}


def context() -> tuple[data.Revision,dict]:
    return st.session_state['db_revision'],st.session_state['scope']


def score_caption(stamp: data.Revision, scope: dict) -> None:
    meta=data.run(stamp,scope['run_id'])
    st.caption(f"Nguồn: {meta['experiment_id']} · Kết quả mô phỏng đã lưu · Score {meta['score_start']} → {meta['score_end']} (giao với bộ lọc ngày). Setup tính riêng; không phải dữ liệu thời gian thực.")


def origin_picker(stamp: data.Revision, scope: dict, key: str, *, decision: bool=False) -> str:
    frame=data.forecasts(stamp,scope['run_id'])
    if decision:
        weeks=frame.forecast_origin+pd.Timedelta(weeks=1)
        frame=frame.loc[weeks.between(pd.Timestamp(scope['start']),pd.Timestamp(scope['end']))]
    else:
        frame=data.select(frame,scope,'target_week')
    origins=sorted(frame.forecast_origin.dt.strftime('%Y-%m-%d').unique().tolist())
    if not origins:st.info('Không có forecast origin được lưu.');st.stop()
    return st.selectbox('Forecast origin — tuần gần nhất đã biết',origins,key=key)
