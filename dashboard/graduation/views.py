"""Small business views; all forecasting/simulation remains in existing services."""
from __future__ import annotations

from datetime import date
from html import escape
from pathlib import Path
import runpy
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.common import LABELS, context
from dashboard.components.retail import section
from dashboard.components.tables import data_table
from dashboard.graduation.professional import (
    STATUS_STYLES,
    chart as render_chart,
    insights,
    metric,
    number,
)
from dashboard.services import data, decisions, professional as pro, graduation as service, retail
from dashboard.utils.exports import vn2_csv

POLICIES_VI = {
    'order_up_to': 'Bù lên mức mục tiêu',
    'official': 'Đối chứng VN2',
    'safety_stock': 'Tồn kho an toàn',
    'projected': 'Tồn dự kiến',
    'quantile': 'Theo phân vị',
    'fixed_wos': 'Số tuần dự trữ',
}

MODEL_PAGES = {
    'overview': ('ra_overview_model', 'EXP02'),
    'forecast': ('ge_forecast_model', 'EXP02'),
    'inventory': ('ge_inventory_model', 'EXP02'),
    'orders': ('ge_orders_model', 'EXP02'),
}


def model_picker(
    stamp: data.Revision,
    key: str,
    default: str = 'EXP02',
    *,
    include_all: bool = False,
) -> dict:
    catalog = data.catalog(stamp)
    if not include_all:
        catalog = catalog.loc[catalog.experiment_id.isin(service.REPRESENTATIVES)]
    options = catalog.run_id.tolist()
    preferred = service.run_id(stamp, default)
    labels = {
        r.run_id: f'{service.REPRESENTATIVES.get(r.experiment_id, r.model_name)} · {POLICIES_VI.get(r.policy_name, r.policy_name)}'
        + (f' · {r.experiment_id}' if include_all else '')
        for r in catalog.itertuples()
    }
    chosen = st.selectbox(
        'Mô hình / chính sách đã lưu',
        options,
        index=options.index(preferred),
        format_func=lambda x: labels[x],
        key=key,
        persist_state='session',
    )
    return data.run(stamp, chosen)


def shared_filters(stamp: data.Revision, active_page: str = 'overview') -> tuple[dict, dict | None]:
    """Render unified horizontal filter row matching the workspace prototype."""
    pairs = data.pairs(stamp)
    first, last = data.date_bounds(stamp)
    a, b, c, d, e = st.columns([0.95, 0.95, 1.4, 1.55, 0.72], vertical_alignment='bottom')
    stores = [None] + sorted(pairs.store_id.unique().tolist())
    with a:
        store = st.selectbox(
            'Cửa hàng',
            stores,
            format_func=lambda x: 'Tất cả' if x is None else str(x),
            key='ge_store',
            persist_state='session',
            placeholder='Tất cả',
        )
    choices = pairs if store is None else pairs.loc[pairs.store_id.eq(store)]
    products = [None] + sorted(choices.product_id.unique().tolist())
    if st.session_state.get('ge_product') not in products:
        st.session_state['ge_product'] = None
    with b:
        product = st.selectbox(
            'Sản phẩm',
            products,
            format_func=lambda x: 'Tất cả' if x is None else str(x),
            key='ge_product',
            persist_state='session',
            placeholder='Tất cả',
        )
    with c:
        if 'ge_dates' not in st.session_state:
            st.session_state['ge_dates'] = (date.fromisoformat(first), date.fromisoformat(last))
        period = st.date_input(
            'Phạm vi thời gian',
            min_value=date.fromisoformat(first),
            max_value=date.fromisoformat(last),
            format='DD/MM/YYYY',
            key='ge_dates',
            persist_state='session',
        )
    active_meta: dict | None = None
    matched_pairs = len(choices if product is None else choices.loc[choices.product_id.eq(product)])
    with d:
        if active_page in MODEL_PAGES:
            picker_key, default_exp = MODEL_PAGES[active_page]
            active_meta = model_picker(stamp, picker_key, default_exp)
        elif active_page == 'analysis':
            st.html(
                '<div class="ri-scope-lbl">Phạm vi mô hình</div>'
                f'<div class="st-key-ri_scope_badge">Lịch sử VN2 · {number(matched_pairs)} cặp đang lọc</div>'
            )
        else:
            st.html(
                '<div class="ri-scope-lbl">Phạm vi đối chiếu</div>'
                '<div class="st-key-ri_scope_badge">5 đại diện &amp; 16 cấu hình đã lưu</div>'
            )

    def reset() -> None:
        st.session_state['ge_store'] = None
        st.session_state['ge_product'] = None
        st.session_state['ge_dates'] = (date.fromisoformat(first), date.fromisoformat(last))

    with e:
        st.button('Đặt lại', icon=':material/restart_alt:', on_click=reset, key='pro_reset', width='stretch')

    if not isinstance(period, (tuple, list)) or len(period) != 2:
        st.info('Chọn đủ ngày bắt đầu và kết thúc.')
        st.stop()

    scope = {
        'run_id': active_meta['run_id'] if active_meta else service.run_id(stamp, 'EXP01'),
        'store': store,
        'product': product,
        'start': str(period[0]),
        'end': str(period[1]),
        'pair_keys': None,
        'matched_pairs': matched_pairs,
    }
    return scope, active_meta


def render_notice(
    stamp: data.Revision,
    scope: dict,
    active_page: str,
    active_meta: dict | None,
) -> None:
    """Render concise workspace provenance strip directly under the filter bar."""
    n_pairs = number(scope.get('matched_pairs', len(data.scoped_pairs(stamp, scope))))
    if active_page == 'analysis':
        left_html = (
            '<strong>Dữ liệu lịch sử VN2</strong>'
            '<span class="ri-notice-sep">|</span>'
            f'<span>{escape(n_pairs)} cặp thực tế · Chỉ tuần quan sát lịch sử</span>'
        )
        observed = data.observations_scoped(stamp, scope, include_test=False)
        date_column, period_label = 'week_start', 'Lịch sử đang xem'
    elif active_page == 'compare':
        left_html = (
            '<strong>Đối chiếu 16 cấu hình &amp; 5 đại diện</strong>'
            '<span class="ri-notice-sep">|</span>'
            f'<span>{escape(n_pairs)} cặp thực tế · Giao bộ lọc đang chọn</span>'
        )
        observed = data.score_rows(stamp, scope['run_id'], scope)
        date_column, period_label = 'week_start', 'Tuần chấm điểm đang xem'
    else:
        meta = active_meta or data.run(stamp, scope['run_id'])
        left_html = (
            f"<strong>{escape(meta['experiment_id'])} · {escape(meta['model_name'])} + {escape(meta['policy_name'])}</strong>"
            '<span class="ri-notice-sep">|</span>'
            f'<span>Mô phỏng lịch sử VN2 · {escape(n_pairs)} cặp thực tế</span>'
        )
        date_column = 'week_start'
        if active_page == 'inventory':
            observed = data.run_results(stamp, meta['run_id'], scope)
            period_label = 'Tuần mô phỏng đang xem (gồm khởi tạo nếu có)'
        elif active_page == 'orders':
            observed = data.query(
                'SELECT DISTINCT decision_week FROM PurchaseOrders WHERE run_id=? AND decision_week BETWEEN ? AND ? ORDER BY decision_week',
                (meta['run_id'], scope['start'], scope['end']), stamp)
            date_column, period_label = 'decision_week', 'Tuần quyết định đang xem'
        elif active_page == 'forecast':
            clauses = ['run_id=?', 'quantile=-1', 'target_week BETWEEN ? AND ?']
            params = [meta['run_id'], scope['start'], scope['end']]
            for field, column in [('store','store_id'), ('product','product_id')]:
                if scope.get(field) is not None:
                    clauses.append(column+'=?')
                    params.append(int(scope[field]))
            observed = data.query(
                'SELECT DISTINCT target_week AS week_start FROM Forecasts WHERE '+' AND '.join(clauses),
                tuple(params), stamp)
            period_label = 'Tuần đích trong bộ lọc chung'
        else:
            observed = data.score_rows(stamp, meta['run_id'], scope)
            period_label = 'Tuần chấm điểm đang xem'
    if observed.empty:
        right_html = '<span>Chưa có tuần dữ liệu khớp khoảng lọc</span>'
    else:
        dates = pd.to_datetime(observed[date_column])
        right_html = f'<span>{period_label}: {dates.min():%d/%m/%Y} – {dates.max():%d/%m/%Y}</span>'
    with st.container(key='ri_notice'):
        st.html(f'<div class="ri-notice-row"><span>{left_html}</span>{right_html}</div>')


def table(
    frame: pd.DataFrame,
    *,
    key: str | None = None,
    export: str | None = None,
    searchable: bool = False,
    best_directions: dict[str, str] | None = None,
) -> None:
    data_table(
        frame,
        title='Dữ liệu chi tiết',
        labels={
            **LABELS,
            'forecast_next': 'Dự báo tuần tiếp (đv)',
            'status': 'Trạng thái tuần',
            'forecast_error': 'Sai số dự báo − thực tế (đv)',
            'method': 'Phương pháp',
            'decision_runtime_s': 'Tổng thời gian replay (giây)',
            'decision_count': 'Số kỳ quyết định',
            'actual': 'Thực tế quan sát (đv)',
            'n_pairs': 'Cặp có cả actual/forecast',
            'expected_pairs': 'Cặp trong bộ lọc',
        },
        key=key,
        export_filename=export,
        searchable=searchable,
        status_styles=STATUS_STYLES if 'status' in frame.columns else None,
        best_directions=best_directions,
    )


def empty(frame: pd.DataFrame, text: str = 'Không có dữ liệu trong phạm vi đã chọn.') -> None:
    if frame.empty:
        st.info(text)
        st.stop()


def overview() -> None:
    stamp, scope = context()
    meta = st.session_state.get('ri_top_meta') or model_picker(stamp, 'ra_overview_model')
    rows = data.score_rows(stamp, meta['run_id'], scope)
    stats = data.summarize(rows)
    pairs = data.scoped_pairs(stamp, scope)

    section(
        'Chỉ số tổng quan',
        '',
        'overview',
        right_label=f"{meta['experiment_id']} · Tuần chấm điểm 3–8 giao bộ lọc",
    )
    cols = st.columns(4)
    values = [
        number(pairs.store_id.nunique()),
        number(pairs.product_id.nunique()),
        number(stats['total_cost'], 1, 'EUR') if stats else '—',
        number(stats['fill_rate'] * 100, 1, '%') if stats else '—',
    ]
    helps = [
        'Danh mục cửa hàng phù hợp bộ lọc.',
        'Danh mục sản phẩm phù hợp bộ lọc.',
        'Holding Cost (lưu kho) + Shortage Cost (thiếu hàng), chỉ tuần chấm điểm 3–8 giao bộ lọc.',
        'Fill Rate = tổng lượng phục vụ / tổng nhu cầu mô phỏng; không trung bình tỷ lệ từng SKU.',
    ]
    notes = [
        'Danh mục theo bộ lọc',
        'Mã sản phẩm theo bộ lọc',
        'Trong phạm vi tính điểm',
        'Fill rate có trọng số nhu cầu',
    ]
    for i, (col, label, value) in enumerate(zip(cols, ['Cửa hàng', 'Sản phẩm', 'Chi phí tồn kho', 'Mức độ phục vụ'], values)):
        with col:
            metric(label, value, icon=['store', 'category', 'payments', 'verified'][i], key=f'overview_{i}', help=helps[i], note=notes[i])

    empty(rows, 'Khoảng thời gian này chưa có kết quả mô phỏng được chấm điểm. Chọn thời gian có các tuần kiểm thử đã lưu.')

    board, reduction = pro.benchmark_comparison(service.comparison(stamp, scope), meta['run_id'])
    weekly = rows.groupby('week_start', as_index=False)[['holding_cost', 'shortage_cost']].sum()
    weekly['total_cost'] = weekly.holding_cost + weekly.shortage_cost

    left, right = st.columns([1.65, 1.0], gap='medium')
    with left:
        plot = weekly.rename(columns={'holding_cost': 'Lưu kho', 'shortage_cost': 'Thiếu hàng'})
        render_chart(
            px.bar(plot, x='week_start', y=['Lưu kho', 'Thiếu hàng'], labels=LABELS, color_discrete_sequence=['#2563EB', '#94A3B8']),
            'Chi phí tồn kho theo tuần',
            'ge_cost',
            subtitle='Chi phí lưu kho và chi phí thiếu hàng',
            badge=meta['experiment_id'],
            x_title=None,
            y_title='EUR',
            height=245,
            shortage_color='#94A3B8',
        )
    with right:
        if stats['total_cost'] > 0:
            hold_pct = stats['holding_cost'] / stats['total_cost'] * 100
            short_pct = stats['shortage_cost'] / stats['total_cost'] * 100
            pie = px.pie(
                names=['Lưu kho', 'Thiếu hàng'],
                values=[stats['holding_cost'], stats['shortage_cost']],
                hole=0.72,
                color_discrete_sequence=['#2563EB', '#CBD5E1'],
            )
            pie.update_traces(textinfo='percent', textfont_size=11, sort=False)
            pie.update_layout(
                annotations=[
                    {
                        'text': f"<b>{number(stats['total_cost'], 1)}</b><br><span style='font-size:10px;color:#64748B'>EUR</span>",
                        'x': 0.5,
                        'y': 0.5,
                        'font': {'size': 17, 'color': '#0F172A'},
                        'showarrow': False,
                    }
                ]
            )
            with st.container(key='pro_chart_ge_mix'):
                render_chart(
                    pie,
                    'Cơ cấu chi phí',
                    'ge_mix',
                    subtitle='Tách hai thành phần chi phí',
                    badge='Tỷ trọng EUR',
                    height=225,
                    shortage_color='#CBD5E1',
                    inside_container=False,
                )
                st.caption(f"Lưu kho {number(hold_pct, 1, '%')} · Thiếu hàng {number(short_pct, 1, '%')}")
        else:
            st.info('Không phát sinh chi phí trong phạm vi này; không có cơ cấu chi phí để vẽ.')

    peak = weekly.loc[weekly.total_cost.idxmax()]
    gap_text = ''
    bench_tone = 'green' if reduction > 0 else 'red' if reduction < 0 else 'blue'
    if not board.empty:
        reference = board.loc[board.experiment_id.eq('EXP01')].iloc[0]
        gap = (stats['fill_rate'] - reference.fill_rate) * 100
        gap_text = f" · Fill rate {number(gap, 2)} điểm % so với Benchmark EXP01"

    structured_notes: list[tuple[str, str, str]] = [
        (
            f"Đối chứng Benchmark: Tiết kiệm {number(reduction * 100, 2, '%')}",
            f"Tính trên cùng SKU & tuần chấm điểm (dương là giảm chi phí){gap_text}.",
            bench_tone,
        ),
        (
            f"Tuần chi phí cao nhất: {peak.week_start:%d/%m/%Y} ({number(peak.total_cost, 1)} EUR)",
            f"Cửa hàng {pairs.store_id.nunique()} · Sản phẩm {pairs.product_id.nunique()} · {len(pairs)} cặp thực tế.",
            'blue',
        ),
    ]
    if not board.empty:
        raw_comp = pro.comparison_insights(board)
        if raw_comp:
            structured_notes.append(('Tương quan cấu hình', raw_comp[0], 'blue'))

    left_b, right_b = st.columns([1.65, 1.0], gap='medium')
    with left_b:
        with st.container(key='pro_chart_ri_overview_demand'):
            hdr, ctl = st.columns([3.0, 1.35], vertical_alignment='center')
            with ctl:
                horizon = st.selectbox(
                    'Horizon đối chiếu',
                    [3, 1, 2],
                    format_func=lambda h: f'H{h} · Sau {h} tuần',
                    key='ri_overview_horizon',
                    label_visibility='collapsed',
                )
            with hdr:
                st.html(
                    '<div class="ri-panel-head" style="margin-bottom:0">'
                    '<div><div class="ri-panel-title">Nhu cầu thực tế và dự báo</div>'
                    '<p class="ri-panel-sub">Theo tuần đích · Doanh số CSV là nhu cầu đầu vào mô phỏng</p></div>'
                    '</div>'
                )
            demand = retail.demand_comparison(stamp, meta['run_id'], scope, horizon)
            if demand.empty:
                st.info('Chưa có actual và dự báo khớp horizon trong khoảng này. Không thay dữ liệu thiếu bằng 0.')
            else:
                fig = go.Figure()
                fig.add_scatter(
                    x=demand.week_start,
                    y=demand.actual,
                    name='Thực tế quan sát',
                    mode='lines+markers',
                    line={'color': '#0F172A', 'width': 2.5},
                    marker={'size': 6, 'color': '#0F172A'},
                )
                fig.add_scatter(
                    x=demand.week_start,
                    y=demand.prediction,
                    name=f'Dự báo H{horizon}',
                    mode='lines+markers',
                    line={'color': '#2563EB', 'width': 2.5, 'dash': 'dash'},
                    marker={'size': 6, 'color': '#2563EB'},
                )
                render_chart(
                    fig,
                    '',
                    'ri_overview_demand',
                    alt=f'Nhu cầu thực tế quan sát và dự báo H{horizon} theo tuần đích, đơn vị sản phẩm',
                    x_title=None,
                    y_title='Đơn vị',
                    height=245,
                    inside_container=False,
                )
                st.caption(
                    f'Mỗi SKU–tuần chỉ xuất hiện một lần ở H{horizon}. H1/H2 có thể chưa phủ các tuần cuối do chỉ có 6 kỳ ra quyết định; không nối thêm dự báo.'
                )
                if demand.n_pairs.lt(demand.expected_pairs).any():
                    st.warning('Một số tuần chưa đủ cặp có cả actual và forecast. Đồ thị chỉ cộng các cặp khớp; xem coverage khi xuất bảng.')
    with right_b:
        insights(
            structured_notes,
            title='Nhận định điều hành',
            subtitle='Cách đọc kết quả hiện tại',
        )

    with st.expander('Đối chiếu chi tiết với Official Benchmark', key='ri_reference', on_change='rerun') as reference_panel:
        if reference_panel.open and not board.empty:
            table(board[['experiment_id', 'model_name', 'total_cost', 'fill_rate']], key='ri_reference_table')
            if not demand.empty:
                table(demand, key='ri_demand_table', export='actual_forecast_coverage.csv')

    with st.container(key='ri_panel_attention'):
        section('Danh sách cần chú ý', 'Ưu tiên xem các cặp có chi phí thiếu hàng lớn nhất trong mô phỏng.', 'attention')
        attention = (
            rows.groupby(['store_id', 'product_id'], as_index=False)
            .agg(lost_sales=('lost_sales', 'sum'), shortage_cost=('shortage_cost', 'sum'))
            .sort_values('shortage_cost', ascending=False)
            .head(10)
        )
        table(attention, key='ri_attention', export='shortage_attention.csv')


def analysis() -> None:
    stamp, scope = context()
    history = data.observations_scoped(stamp, scope, include_test=False)
    empty(history, 'Không có dữ liệu lịch sử trong thời gian này. Hãy chọn các tuần lịch sử.')

    known = history.in_stock.dropna()
    zero_pct = number(history.units.eq(0).mean() * 100, 1, '%')
    zero_cnt = number(history.units.eq(0).sum())
    stockout_pct = number((1 - known.astype(bool).mean()) * 100, 1, '%') if len(known) else '—'
    n_pairs = number(len(history[['store_id', 'product_id']].drop_duplicates()))
    n_weeks = number(history.week_start.nunique())

    section(
        'Chỉ số phân tích',
        '',
        'data_profile',
        right_label=f'{history.week_start.min():%d/%m/%Y} – {history.week_start.max():%d/%m/%Y} · Không gồm Official Test',
    )
    cols = st.columns(4)
    cards = [
        ('Cửa hàng', number(history.store_id.nunique()), 'store', 'Số cửa hàng có quan sát trong bộ lọc.', 'Danh mục đang lọc'),
        ('Sản phẩm', number(history.product_id.nunique()), 'category', 'Số sản phẩm có quan sát trong bộ lọc.', 'Mã sản phẩm thực tế'),
        ('Tổng lượng bán', number(history.units.sum(), 0, 'đv'), 'shopping_bag', 'Tổng doanh số quan sát, không phải nhu cầu tiềm ẩn.', f'{number(len(history))} dòng quan sát'),
        ('Cặp cửa hàng–sản phẩm', n_pairs, 'link', 'Chỉ đếm cặp thực tế, không lấy tích hai danh mục.', f'{n_weeks} tuần · 0 bán {zero_pct}'),
    ]
    for i, (col, item) in enumerate(zip(cols, cards)):
        lbl, val, ic, hp, nt = item
        with col:
            metric(lbl, val, icon=ic, help=hp, key=f'analysis_{i}', note=nt)

    weekly = history.groupby('week_start', as_index=False).units.sum()
    left, right = st.columns([1.65, 1.0], gap='medium')
    with left:
        render_chart(
            px.line(weekly, x='week_start', y='units', labels=LABELS),
            'Nhu cầu lịch sử theo tuần',
            'ge_sales',
            subtitle='Tổng hợp doanh số quan sát theo bộ lọc',
            badge='Lịch sử VN2',
            x_title=None,
            y_title='Đơn vị',
            height=250,
        )
    with right:
        insights(
            [
                (
                    f'Quy mô: {n_weeks} tuần · {number(len(history))} quan sát',
                    'Mỗi dòng là một cặp Store–Product thực tế; không gộp cặp không tồn tại.',
                    'blue',
                ),
                (
                    f'Doanh số bằng 0: {zero_pct} ({zero_cnt} dòng)',
                    'Không quy mọi số 0 thành stockout theo nguyên tắc dữ liệu VN2.',
                    'blue',
                ),
                (
                    f'Cờ hết hàng (In Stock = False): {stockout_pct}',
                    'Cờ hết hàng chỉ cho biết trạng thái; không xác định lượng cầu bị mất.',
                    'red' if len(known) and known.eq(False).any() else 'green' if len(known) else 'blue',
                ),
            ],
            title='Thông tin phân tích',
            subtitle='Chất lượng và phạm vi dữ liệu lịch sử',
        )

    products, stores = pro.historical_rankings(history)
    a, b = st.columns(2, gap='medium')
    with a:
        fig = px.bar(products, x='units', y='product_id', orientation='h', color_discrete_sequence=['#2563EB'])
        fig.update_yaxes(autorange='reversed')
        render_chart(fig, 'Top 10 sản phẩm theo lượng bán', 'ra_top_products', subtitle='Tổng đơn vị trong phạm vi lọc', x_title='Đơn vị', y_title='Sản phẩm', height=270)
    with b:
        fig = px.bar(stores, x='units', y='store_id', orientation='h', color_discrete_sequence=['#2563EB'])
        fig.update_yaxes(autorange='reversed')
        render_chart(fig, 'Lượng bán giữa các cửa hàng', 'pro_stores', subtitle='Top 10 cửa hàng dẫn đầu', x_title='Đơn vị', y_title='Cửa hàng', height=270)

    with st.container(key='ri_panel_lookup'):
        section('Danh mục dữ liệu & tra cứu', 'Tìm theo nội dung bảng, sắp xếp cột và tải CSV từ phạm vi đang xem. Không điền thiếu hoặc loại outlier.', 'lookup')
        table(history, key='pro_history_table', export='historical_sales.csv', searchable=True)

    with st.expander('Phân bố lượng bán', key='ra_distribution', on_change='rerun') as distribution:
        if distribution.open:
            render_chart(
                px.histogram(history, x='units', nbins=30, color_discrete_sequence=['#2563EB']),
                'Phân bố lượng bán theo quan sát',
                'ra_histogram',
                x_title='Lượng bán (đơn vị / cặp / tuần)',
                y_title='Số quan sát',
                height=260,
            )
            st.caption('Giữ cả quan sát bằng 0 và giá trị lớn; không loại outlier để làm đẹp phân phối.')

    with st.expander('Chi tiết phân nhóm và chất lượng', key='ge_details', on_change='rerun') as detail:
        if detail.open:
            st.caption('SBC/ABC–XYZ tính trên toàn lịch sử chỉ để mô tả; không dùng như nhãn fit trước cho validation.')
            table(data.select(data.pair_catalog_enriched(stamp), scope, None))
            if st.button('Kiểm tra checksum tài sản', key='ge_checksums'):
                table(data.source_checks(stamp))


def forecast() -> None:
    stamp, scope = context()
    meta = st.session_state.get('ri_top_meta') or model_picker(stamp, 'ge_forecast_model')
    scope = {**scope, 'run_id': meta['run_id']}
    pairs = data.scoped_pairs(stamp, scope)
    options = list(pairs[['store_id', 'product_id']].itertuples(index=False, name=None))
    if not options:
        st.info('Không có chuỗi cửa hàng–sản phẩm phù hợp.')
        st.stop()

    with st.container(key='ri_subfilter'):
        pair_col, origin_col, history_col = st.columns([1.5, 1.15, 0.8], vertical_alignment='bottom')
        with pair_col:
            pair = st.selectbox(
                'Chuỗi cần dự báo',
                options,
                format_func=lambda x: f'Cửa hàng {x[0]} · Sản phẩm {x[1]}',
                key='ge_forecast_pair',
            )
        frame = data.forecasts_for_sku(stamp, scope['run_id'], int(pair[0]), int(pair[1]), scope['start'], scope['end'])
        empty(frame, 'Chưa có dự báo đã lưu trong khoảng thời gian này. Không tự huấn luyện mới.')
        support = frame.loc[frame['quantile'].eq(-1)].groupby('forecast_origin').horizon.agg(lambda v: set(v) == {1, 2, 3})
        origins = sorted(pd.DatetimeIndex(support.loc[support].index).strftime('%Y-%m-%d').tolist())
        if not origins:
            st.info('Khoảng thời gian cần chứa đủ ba tuần đích H1–H3 của ít nhất một thời điểm dự báo.')
            st.stop()
        with origin_col:
            origin = st.selectbox(
                'Thời điểm dự báo — tuần đã biết',
                origins,
                format_func=lambda v: pd.Timestamp(v).strftime('%d/%m/%Y'),
                key='ge_forecast_origin',
            )
        with history_col:
            lookback = st.selectbox('Số tuần lịch sử hiển thị', [13, 26, 52], index=1, key='pro_lookback')

    point = frame.loc[frame.forecast_origin.eq(pd.Timestamp(origin)) & frame['quantile'].eq(-1)].sort_values('horizon')
    empty(point)

    section(
        'Chỉ số dự báo H1–H3',
        '',
        'forecast_result',
        right_label=f'Cửa hàng {pair[0]} · Sản phẩm {pair[1]} · Origin {pd.Timestamp(origin):%d/%m/%Y}',
    )
    cols = st.columns(4)
    for h, col in zip([1, 2, 3], cols[:3]):
        row = point.loc[point.horizon.eq(h)]
        with col:
            metric(
                f'Dự báo sau {h} tuần',
                number(row.prediction.iloc[0], 2, 'đv') if len(row) else '—',
                icon='timeline',
                help='Dự báo đã lưu cho chuỗi và origin đang xem; không fit mới.',
                key=f'h{h}',
                note=f'Tuần đích {row.target_week.iloc[0]:%d/%m/%Y}' if len(row) else 'Chưa có dự báo',
            )
    with cols[3]:
        metric(
            'Tổng 3 tuần (H1–H3)',
            number(point.prediction.sum(), 2, 'đv'),
            icon='functions',
            help='Tổng lượng dự báo đã lưu qua cả ba tuần đích H1–H3 của origin đang xem.',
            key='h_total',
            note=f"Phương pháp: {meta['model_name']}",
        )

    past = data.observations_scoped(
        stamp,
        {**scope, 'store': pair[0], 'product': pair[1], 'start': data.date_bounds(stamp)[0], 'end': origin},
        include_test=True,
    ).tail(lookback)
    fig = go.Figure()
    fig.add_scatter(x=past.week_start, y=past.units, name='Doanh số đã biết', line={'color': '#0F172A', 'width': 2.2})
    fig.add_scatter(x=point.target_week, y=point.prediction, name='Dự báo', mode='lines+markers', line={'color': '#2563EB', 'width': 2.5}, marker={'size': 7})
    fig.add_scatter(x=point.target_week, y=point.actual, name='Thực tế hậu kiểm', mode='lines+markers', line={'dash': 'dot', 'color': '#0F172A', 'width': 2})
    fig.add_vrect(x0=origin, x1=str(point.target_week.max()), fillcolor='#DBEAFE', opacity=0.35, line_width=0, layer='below')
    fig.add_shape(type='line', x0=origin, x1=origin, y0=0, y1=1, yref='paper', line={'color': '#64748B', 'dash': 'dash'})

    left, right = st.columns([1.65, 1.0], gap='medium')
    with left:
        render_chart(
            fig,
            'Nhu cầu thực tế và dự báo H1–H3',
            'ge_forecast_plot',
            subtitle='Đường navy: lịch sử · Đường xanh: dự báo · Chấm đoạn: hậu kiểm',
            badge=meta['experiment_id'],
            x_title=None,
            y_title='Đơn vị',
            height=295,
        )
    with right:
        with st.container(key='ri_panel_forecast_metrics'):
            st.html(
                '<div class="ri-panel-head">'
                '<div><div class="ri-panel-title">Chất lượng &amp; diễn giải</div>'
                '<p class="ri-panel-sub">Tính trên toàn bộ origins và tuần đích trong bộ lọc</p></div>'
                '</div>'
            )
            metrics = service.point_metrics(frame)
            with st.grid('auto', min_column_width=110, key='ri_forecast_scores'):
                for name in ['MAE', 'RMSE', 'WAPE']:
                    val = metrics.get(name, float('nan'))
                    st.metric(
                        name,
                        number(val * 100, 1, '%') if name == 'WAPE' else number(val, 3, 'đv'),
                        help={
                            'MAE': 'Trung bình độ lớn sai số; cùng đơn vị lượng bán.',
                            'RMSE': 'Căn trung bình bình phương sai số; nhạy hơn với sai số lớn.',
                            'WAPE': 'Tổng độ lớn sai số / tổng doanh số thực tế; không xác định nếu mẫu số bằng 0.',
                        }[name],
                    )
            st.html(
                '<div class="ri-insight-row"><span class="ri-kicon">i</span><div>'
                '<div class="ri-insight-title">Ranh giới origin</div>'
                '<div class="ri-insight-body">Actual sau origin chỉ hiển thị để hậu kiểm, không dùng fit lại mô hình.</div>'
                '</div></div>'
                '<div class="ri-insight-row"><span class="ri-kicon">i</span><div>'
                f'<div class="ri-insight-title">Origin {pd.Timestamp(origin):%d/%m/%Y}</div>'
                f'<div class="ri-insight-body">Tổng dự báo ba tuần: {number(point.prediction.sum(), 2)} đv (actual hậu kiểm đủ 3 tuần: {number(point.actual.sum(min_count=len(point)), 2)} đv).</div>'
                '</div></div>'
            )

    with st.container(key='ri_panel_forecast_table'):
        section(
            'Chi tiết dự báo',
            'Bảng đối chiếu tuần đích, dự báo H1–H3 đã lưu và sai số hậu kiểm.',
            'forecast_read',
        )
        display = point[['target_week', 'horizon', 'prediction', 'actual']].copy()
        display['forecast_error'] = display.prediction - display.actual
        display['method'] = meta['model_name']
        table(display, key='pro_forecast_table', export='forecast.csv')


def compare() -> None:
    stamp, scope = context()
    frame = service.comparison(stamp, scope)
    empty(frame, 'Không có kết quả chấm điểm trong thời gian đã chọn.')

    section(
        'Các mục tiêu được đánh giá riêng',
        '',
        'compare_objectives',
        right_label='5 đại diện minh họa · 16 cấu hình đầy đủ',
    )
    reps = frame.loc[frame.experiment_id.isin(service.REPRESENTATIVES)].copy()
    reps['Mô hình'] = reps.experiment_id.map(service.REPRESENTATIVES)

    for col, label, value, icon, note in zip(
        st.columns(4),
        ['Chi phí thấp nhất', 'MAE thấp nhất', 'Phục vụ cao nhất', 'Cấu hình có kết quả'],
        [
            number(frame.total_cost.min(), 1, 'EUR'),
            number(frame.MAE.min(), 3, 'đv'),
            number(frame.fill_rate.max() * 100, 1, '%'),
            str(len(frame)),
        ],
        ['payments', 'straighten', 'verified', 'layers'],
        ['Có thể khác mô hình MAE nhỏ nhất', 'Sai số dự báo trung bình', 'Fill rate trọng số nhu cầu', 'Tập thí nghiệm hợp lệ'],
    ):
        with col:
            metric(
                label,
                value,
                icon=icon,
                help='Tính trên toàn bộ cấu hình có dữ liệu trong phạm vi lọc, mỗi chỉ số có thể thuộc mô hình khác nhau.',
                key='compare_' + icon,
                note=note,
            )

    left, right = st.columns([1.65, 1.0], gap='medium')
    with left:
        fig_sc = px.scatter(
            frame,
            x='total_cost',
            y='fill_rate',
            hover_name='experiment_id',
            labels=LABELS,
            color_discrete_sequence=['#2563EB'],
        )
        fig_sc.update_traces(marker={'size': 10, 'line': {'width': 1, 'color': '#FFFFFF'}})
        render_chart(
            fig_sc,
            'Chi phí thấp có đi cùng phục vụ cao?',
            'pro_compare_scatter',
            subtitle='Đánh đổi tổng chi phí (EUR) và fill rate trên tất cả cấu hình',
            badge='Trade-off',
            x_title='Chi phí (EUR)',
            y_title='Mức phục vụ',
            height=265,
            percent=True,
        )
    with right:
        raw_ins = pro.comparison_insights(frame)
        structured = [(line.split(':', 1)[0], line.split(':', 1)[1].strip() if ':' in line else '', 'blue') for line in raw_ins[:3]]
        insights(structured or raw_ins, title='Thông tin phân tích', subtitle='Đọc đúng đánh đổi chi phí – phục vụ')

    c1, c2, c3 = st.columns(3, gap='medium')
    bar_colors = ['#0F172A' if eid == 'EXP01' else '#2563EB' for eid in reps.experiment_id]
    with c1:
        f1 = px.bar(reps, x='MAE', y='Mô hình', orientation='h')
        f1.update_traces(marker_color=bar_colors)
        render_chart(f1, 'Sai số dự báo (MAE)', 'pro_compare_error', subtitle='Năm đại diện', x_title='Đơn vị', height=250)
    with c2:
        f2 = px.bar(reps, x='total_cost', y='Mô hình', orientation='h')
        f2.update_traces(marker_color=bar_colors)
        render_chart(f2, 'Chi phí tồn kho', 'ge_compare_cost', subtitle='Holding + Shortage', x_title='EUR', height=250)
    with c3:
        f3 = px.bar(reps, x='fill_rate', y='Mô hình', orientation='h')
        f3.update_traces(marker_color=bar_colors)
        f3.update_xaxes(tickformat='.0%', range=[0, 1])
        render_chart(f3, 'Mức độ phục vụ', 'ge_compare_service', subtitle='Fill rate', x_title='Tỷ lệ', height=250)

    with st.container(key='ri_panel_compare_table'):
        h_left, h_right = st.columns([2.2, 1.0], vertical_alignment='center')
        with h_left:
            section('Bảng kết quả thực nghiệm', 'Ô xanh chỉ giá trị tốt nhất theo cột; không tự suy ra mô hình tốt nhất trên test.', 'comparison_table')
        with h_right:
            sort = st.selectbox(
                'Sắp xếp bảng theo',
                ['experiment_id', 'total_cost', 'MAE', 'fill_rate'],
                format_func=lambda c: {
                    'experiment_id': 'Mã cấu hình',
                    'total_cost': 'Chi phí tăng dần',
                    'MAE': 'MAE tăng dần',
                    'fill_rate': 'Mức phục vụ giảm dần',
                }[c],
                key='pro_compare_sort',
            )
        tabs = st.tabs(['Năm đại diện', 'Toàn bộ 16 cấu hình'], key='pro_compare_tabs', on_change='rerun')
        directions = {'MAE': 'min', 'RMSE': 'min', 'WAPE': 'min', 'total_cost': 'min', 'fill_rate': 'max'}
        with tabs[0]:
            if tabs[0].open:
                table(
                    reps.sort_values(sort, ascending=sort != 'fill_rate')[
                        ['experiment_id', 'Mô hình', 'MAE', 'RMSE', 'WAPE', 'total_cost', 'fill_rate', 'cost_reduction']
                    ],
                    key='pro_reps',
                    export='representatives.csv',
                    best_directions=directions,
                )
        with tabs[1]:
            if tabs[1].open:
                table(
                    frame.sort_values(sort, ascending=sort != 'fill_rate')[
                        ['experiment_id', 'model_name', 'policy_name', 'MAE', 'RMSE', 'WAPE', 'total_cost', 'fill_rate', 'cost_reduction']
                    ],
                    key='pro_all_models',
                    export='all_models.csv',
                    best_directions=directions,
                )

    with st.expander('Đặc điểm phương pháp và thời gian xử lý', key='ra_runtime', on_change='rerun') as runtime:
        if runtime.open:
            st.markdown(
                'Moving Average dễ giải thích nhưng phản ứng chậm khi mức bán đổi. '
                'Croston tách lượng bán khác 0 và khoảng cách giữa chúng; không mặc định xử lý được mọi xu hướng. '
                'LightGBM/CatBoost học quan hệ từ nhiều chuỗi và feature; độ phức tạp cao hơn không bảo đảm chi phí thấp hơn.'
            )
            timing = pro.replay_runtime()
            if timing.empty:
                st.info('Chưa có artifact thời gian xử lý đã lưu.')
            else:
                table(timing, key='ra_runtime_table', export='replay_runtime.csv')
                st.caption(
                    'Tổng thời gian replay trên toàn danh mục, các kỳ quyết định đã lưu; không đổi theo bộ lọc SKU/ngày. '
                    'Cache forecast dùng chung và thứ tự chạy ảnh hưởng timing. Loại hàng __shared_quantile__.'
                )
    with st.expander('Toàn bộ cấu hình đã thực nghiệm'):
        table(frame[['experiment_id', 'model_name', 'policy_name', 'MAE', 'RMSE', 'WAPE', 'total_cost', 'fill_rate']])
        st.download_button(
            'Tải bảng so sánh',
            frame.to_csv(index=False).encode('utf-8-sig'),
            'model_comparison.csv',
            'text/csv',
            key='ge_comparison_csv',
        )
    with st.expander('Giải thích mô hình nâng cao', key='ge_explain', on_change='rerun') as advanced:
        if advanced.open:
            meta = model_picker(stamp, 'ge_explain_model', 'EXP06S')
            st.caption('Feature importance/SHAP mẫu Rolling OOF H1 lịch sử; không phải giải thích trọng số final hay đơn hàng đang xem.')
            importance = data.csv('results/forecasting/feature_importance.csv')
            local = importance.loc[importance.model.eq(meta['model_name'])] if 'model' in importance else pd.DataFrame()
            if local.empty:
                st.info('Mô hình này chưa có feature importance/SHAP đã lưu.')
            else:
                table(local[['feature', 'importance', 'mean_abs_shap']].sort_values('mean_abs_shap', ascending=False).head(15))
                values, keys = data.shap_sample_data(meta['model_name'])
                if not values.empty and not keys.empty:
                    st.caption('Mẫu SHAP thực đã lưu; mã cửa hàng/sản phẩm và thời điểm trong bảng mẫu.')
                    table(keys.head(10))
                    table(values.head(10))


def inventory() -> None:
    stamp, scope = context()
    meta = st.session_state.get('ri_top_meta') or model_picker(stamp, 'ge_inventory_model')
    scope = {**scope, 'run_id': meta['run_id']}
    rows = data.run_results(stamp, scope['run_id'], scope)
    empty(rows)
    weeks = sorted(rows.week_start.dt.strftime('%Y-%m-%d').unique())

    with st.container(key='ri_subfilter'):
        w_col, note_col = st.columns([1.0, 2.2], vertical_alignment='center')
        with w_col:
            week = st.selectbox(
                'Snapshot cuối tuần',
                weeks,
                index=len(weeks) - 1,
                format_func=lambda v: pd.Timestamp(v).strftime('%d/%m/%Y'),
                key='ge_inventory_week',
            )
        with note_col:
            st.caption(
                'Tồn kho mô phỏng đã lưu, không phải kho doanh nghiệp thời gian thực. '
                'Snapshot có thể gồm tuần khởi tạo 1–2; so sánh cấu hình chỉ tính tuần chấm điểm 3–8.'
            )

    snapshot = rows.loc[rows.week_start.eq(pd.Timestamp(week))].copy()
    pipeline = data.query('SELECT store_id,product_id,quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=?', (scope['run_id'], week), stamp)
    pipeline = data.select(pipeline, scope, None)
    pending = (
        pipeline.groupby(['store_id', 'product_id'], as_index=False).quantity.sum()
        if not pipeline.empty
        else pd.DataFrame(columns=['store_id', 'product_id', 'quantity'])
    )
    snapshot = snapshot.merge(pending, on=['store_id', 'product_id'], how='left', validate='one_to_one')
    snapshot['pipeline'] = snapshot.quantity.fillna(0)
    snapshot = snapshot.merge(pro.forecast_at_snapshot(stamp, scope['run_id'], week), on=['store_id', 'product_id'], how='left', validate='one_to_one')
    snapshot['status'] = pro.inventory_status(snapshot)
    snapshot['total_cost'] = snapshot.holding_cost + snapshot.shortage_cost
    stats = data.summarize(snapshot)

    section(
        'Trạng thái cuối tuần',
        '',
        'inventory_snapshot',
        right_label=f'Snapshot {pd.Timestamp(week):%d/%m/%Y} · {meta["experiment_id"]}',
    )
    summary = [
        ('Tồn cuối tuần', number(snapshot.end_inventory.sum(), 0, 'đv'), 'inventory_2', 'Tổng on-hand tại snapshot cuối tuần.', 'On-hand cuối kỳ'),
        ('Hàng đang về', number(snapshot.pipeline.sum(), 0, 'đv'), 'local_shipping', 'Tổng pipeline tại snapshot; chưa tính là tồn đã nhận.', 'Pipeline in-transit'),
        ('Thiếu hàng trong tuần', number(stats['lost_sales'], 0, 'đv'), 'warning', 'Lost sales của tuần này; không chuyển thành backorder.', 'Lost sales tuần'),
        ('Chi phí tuần', number(stats['total_cost'], 1, 'EUR'), 'payments', 'Lưu kho + thiếu hàng của tuần snapshot.', 'Lưu kho + thiếu hàng'),
        ('Chi phí lưu kho', number(stats['holding_cost'], 1, 'EUR'), 'warehouse', 'Holding Cost: chi phí phần tồn cuối tuần.', 'Holding cost tuần'),
        ('Chi phí thiếu hàng', number(stats['shortage_cost'], 1, 'EUR'), 'money_off', 'Shortage Cost: chi phí lượng nhu cầu chưa phục vụ.', 'Shortage cost tuần'),
        ('Mức phục vụ tuần', number(stats['fill_rate'] * 100, 1, '%'), 'verified', 'Fill Rate = tổng served / tổng demand; thiếu mẫu số là chưa xác định.', 'Fill rate snapshot'),
        ('Cặp thiếu hàng', number(snapshot.lost_sales.gt(0).sum()), 'category', 'Số cặp Store–Product có lost sales > 0 trong tuần snapshot.', 'SKU có lost sales > 0'),
    ]
    for offset in (0, 4):
        for i, (col, item) in enumerate(zip(st.columns(4), summary[offset : offset + 4])):
            label, value, icon, help_text, note_text = item
            with col:
                metric(label, value, icon=icon, help=help_text, key=f'inventory_{offset + i}', note=note_text)

    trend = rows.groupby('week_start', as_index=False)[['end_inventory', 'lost_sales']].sum()
    trend = trend.rename(columns={'end_inventory': 'Tồn cuối tuần', 'lost_sales': 'Thiếu hàng'})
    weekly = rows.groupby('week_start', as_index=False)[['orders', 'receipts', 'holding_cost', 'shortage_cost']].sum()

    left, right = st.columns([1.65, 1.0], gap='medium')
    with left:
        render_chart(
            px.line(trend, x='week_start', y=['Tồn cuối tuần', 'Thiếu hàng'], labels=LABELS),
            'Diễn biến tồn kho theo tuần',
            'ge_inventory_trend',
            subtitle='Tồn cuối tuần và nhu cầu chưa phục vụ',
            badge=meta['experiment_id'],
            x_title=None,
            y_title='Đơn vị',
            height=260,
        )
    with right:
        insights(
            [
                (
                    f'Tuần {pd.Timestamp(week):%d/%m/%Y}: {number(snapshot.lost_sales.gt(0).sum())} cặp thiếu hàng',
                    'Màu đỏ phản ánh lost sales đã xảy ra trong mô phỏng, không phải xác suất thiếu tương lai.',
                    'red' if snapshot.lost_sales.gt(0).any() else 'green',
                ),
                (
                    'Trạng thái forecast trống',
                    'Không thay thế artifact trống tại snapshot bằng số 0 hay suy đoán tồn dư thừa.',
                    'blue',
                ),
                (
                    'Pipeline đang vận chuyển',
                    f'Tổng {number(snapshot.pipeline.sum(), 0, "đv")} đang về chưa thể dùng đáp ứng nhu cầu trong tuần.',
                    'blue',
                ),
            ],
            title='Thông tin phân tích',
            subtitle='Giải thích tồn kho và thiếu hàng mô phỏng',
        )

    c1, c2 = st.columns(2, gap='medium')
    with c1:
        cost = weekly.rename(columns={'holding_cost': 'Lưu kho', 'shortage_cost': 'Thiếu hàng'})
        render_chart(
            px.bar(cost, x='week_start', y=['Lưu kho', 'Thiếu hàng']),
            'Chi phí lưu kho và thiếu hàng theo tuần',
            'ra_inventory_cost',
            subtitle='Tổng hợp EUR theo từng tuần',
            x_title=None,
            y_title='EUR',
            height=255,
            shortage_color='#94A3B8',
        )
    with c2:
        flow = weekly.rename(columns={'orders': 'Đặt hàng', 'receipts': 'Nhận hàng'})
        render_chart(
            px.bar(flow, x='week_start', y=['Đặt hàng', 'Nhận hàng'], barmode='group', color_discrete_sequence=['#2563EB', '#0F172A']),
            'Hàng đặt và hàng nhận theo tuần',
            'pro_receipts',
            subtitle='Chu kỳ giao hàng Lead time = 2 tuần',
            x_title=None,
            y_title='Đơn vị',
            height=255,
        )

    ranked = rows.assign(total_cost=rows.holding_cost + rows.shortage_cost)
    ranked = ranked.groupby('product_id', as_index=False).total_cost.sum().nlargest(10, 'total_cost')
    ranked.product_id = ranked.product_id.astype(str)
    fig_top = px.bar(ranked, x='total_cost', y='product_id', orientation='h', color_discrete_sequence=['#2563EB'])
    fig_top.update_yaxes(autorange='reversed')
    render_chart(
        fig_top,
        'Top 10 sản phẩm phát sinh chi phí trong khoảng lọc',
        'ra_inventory_top',
        subtitle='Tổng Holding Cost + Shortage Cost',
        x_title='EUR',
        y_title='Sản phẩm',
        height=265,
    )

    with st.container(key='ri_panel_inventory_table'):
        section('Chi tiết tồn kho theo sản phẩm', 'Đỏ: lost sales đã xảy ra. Forecast trống là chưa có artifact tại snapshot.', 'inventory_table')
        table(
            snapshot[
                ['store_id', 'product_id', 'week_start', 'demand', 'end_inventory', 'pipeline', 'forecast_next', 'lost_sales', 'status', 'holding_cost', 'shortage_cost', 'total_cost']
            ],
            key='pro_inventory_table',
            export='inventory_snapshot.csv',
            searchable=True,
        )

    with st.expander('So sánh các tổ hợp mô hình và chính sách', key='ra_policy_comparison', on_change='rerun') as policies:
        if policies.open:
            board = service.comparison(stamp, scope)
            if board.empty:
                st.info('Khoảng lọc chưa có tuần chấm điểm để so sánh.')
            else:
                board['combination'] = board.experiment_id + ' · ' + board.policy_name
                render_chart(
                    px.bar(board.sort_values('total_cost'), x='total_cost', y='combination', orientation='h', color_discrete_sequence=['#2563EB']),
                    'Chi phí từng cấu hình đã lưu',
                    'ra_policy_cost',
                    x_title='EUR',
                    y_title='Tổ hợp',
                    height=420,
                )
                st.caption('Cùng SKU và tuần chấm điểm 3–8 giao bộ lọc. Các cấu hình có thể khác cả forecast và policy; không quy toàn bộ chênh lệch cho riêng chính sách.')


def download_orders(full: pd.DataFrame, stamp: data.Revision, prefix: str) -> None:
    """Export the complete stored decision, independently of workbench filters."""
    payload = vn2_csv(full[['store_id', 'product_id', 'Orders']], data.pairs(stamp))
    st.caption(f'CSV VN2 luôn giữ toàn bộ {number(len(data.pairs(stamp)))} cặp theo đúng template gốc (cửa hàng, sản phẩm, lượng đặt nguyên không âm); bộ lọc chỉ thu gọn bảng xem.')
    st.download_button('Tải đơn hàng CSV chuẩn VN2', payload, 'vn2_orders.csv', 'text/csv', key=f'{prefix}_orders_csv', type='primary')


def order_detail(stamp: data.Revision, scope: dict, meta: dict, prefix: str = 'ge') -> None:
    scope = {**scope, 'run_id': meta['run_id']}
    saved = data.query(
        'SELECT DISTINCT decision_week FROM PurchaseOrders WHERE run_id=? AND decision_week BETWEEN ? AND ? ORDER BY decision_week',
        (scope['run_id'], scope['start'], scope['end']),
        stamp,
    )
    if saved.empty:
        st.info('Không có quyết định đặt hàng trong thời gian này. Chọn các tuần quyết định đã lưu; What-if lịch sử vẫn có thể sử dụng bên dưới.')
        return

    with st.container(key='ri_subfilter' if prefix == 'ge' else f'ri_subfilter_{prefix}'):
        week_col, search_col, pos_col = st.columns([1.0, 1.7, 1.1], vertical_alignment='bottom')
        with week_col:
            week = st.selectbox(
                'Tuần đặt hàng',
                saved.decision_week.tolist(),
                format_func=lambda v: pd.Timestamp(v).strftime('%d/%m/%Y'),
                key=f'{prefix}_order_week',
            )
        with search_col:
            q = st.text_input('Tìm cửa hàng hoặc sản phẩm', key=prefix + '_search', placeholder='Nhập mã cửa hàng hoặc sản phẩm')
        with pos_col:
            only_positive = st.checkbox(
                'Chỉ hiển thị cặp cần đặt hàng',
                key=prefix + '_only_positive',
                help='Chỉ lọc bảng xem với lượng đặt đã lưu > 0. CSV VN2 vẫn đủ toàn bộ template.',
            )

    origin = (pd.Timestamp(week) - pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    with st.spinner('Đang đối chiếu quyết định với đơn đã lưu…'):
        full = decisions.trace(stamp, scope['run_id'], origin)
    selected = data.select(full, scope, None)
    if selected.empty:
        st.info('Không có sản phẩm phù hợp bộ lọc.')
        return
    selected = selected.copy()
    selected['status'] = pro.order_status(selected)
    selected = pro.filter_order_candidates(selected, only_positive)
    if q.strip():
        selected = selected.loc[selected[['store_id', 'product_id']].astype(str).apply(lambda c: c.str.contains(q.strip(), regex=False)).any(axis=1)]
    if selected.empty:
        st.info('Không tìm thấy cặp khớp từ khóa hoặc điều kiện cần đặt hàng.')
        download_orders(full, stamp, prefix)
        return
    selected = selected.reset_index(drop=True)
    lead = int((pd.Timestamp(selected.arrival_week.iloc[0]) - pd.Timestamp(selected.decision_week.iloc[0])).days // 7)

    section(
        'Chỉ số đặt hàng đã lưu',
        '',
        prefix + '_order',
        right_label=f'Đặt đầu tuần {pd.Timestamp(week):%d/%m/%Y} · Dữ liệu đến {pd.Timestamp(origin):%d/%m/%Y}',
    )
    for col, label, value, icon, note in zip(
        st.columns(4),
        ['Tổng đề xuất đặt', 'Cặp cần đặt hàng', 'Tuần đặt hàng', 'Thời gian giao'],
        [number(selected.Orders.sum(), 0, 'đv'), number(selected.Orders.gt(0).sum()), pd.Timestamp(week).strftime('%d/%m/%Y'), number(lead, 0, 'tuần')],
        ['shopping_cart', 'inventory_2', 'calendar_month', 'local_shipping'],
        ['Tổng đơn trong bộ lọc', 'SKU có lượng đặt > 0', 'Kỳ quyết định đầu tuần', 'Lead time theo quy tắc VN2'],
    ):
        with col:
            metric(
                label,
                value,
                icon=icon,
                help='Tính trên các cặp phù hợp bộ lọc và tìm kiếm đang xem. Không gửi đơn thực tế.',
                key=prefix + '_' + icon,
                note=note,
            )

    detail_slot = st.container()

    with st.container(key=f'ri_panel_orders_{prefix}'):
        section(
            'Danh sách đề xuất đặt hàng',
            'Chọn một dòng trong bảng để cập nhật bảng giải thích phía trên. File VN2 luôn xuất đủ danh mục template.',
            prefix + '_order_list',
        )
        shown = selected[['store_id', 'product_id', 'on_hand', 'pipeline', 'forecast_h1', 'forecast_h2', 'forecast_h3', 'Orders', 'status']]
        event = data_table(
            shown,
            'Danh sách đề xuất — chọn một dòng để giải thích',
            {**LABELS, 'status': 'Trạng thái theo dự báo'},
            key=prefix + '_order_table',
            on_select='rerun',
            selection_mode='single-row',
            status_styles=STATUS_STYLES,
        )
        positions = event.selection.rows if event is not None else []
        if positions and not 0 <= positions[0] < len(selected):
            st.caption('Danh sách đã đổi theo bộ lọc. Vui lòng chọn lại dòng muốn giải thích.')
            positions = []
        if not positions:
            st.caption('Chưa chọn dòng: đang hiển thị dòng đầu tiên trong danh sách hiện tại.')
        picked = pro.choose_row(selected, positions)

    with detail_slot, st.container(key='pro_decision_' + prefix):
        st.subheader(f'Giải thích • Cửa hàng {int(picked.store_id)} / Sản phẩm {int(picked.product_id)}')
        st.caption(f"Phương pháp: {meta['model_name']} · Chính sách: {meta['policy_name']} · Dữ liệu tại origin {origin}")
        a, b, c, d_col = st.columns(4)
        a.metric('Tồn hiện tại', number(picked.on_hand, 0, 'đv'))
        b.metric('Hàng đang về', number(picked.pipeline, 0, 'đv'))
        c.metric('Mức tồn mục tiêu', number(picked.target_inventory, 2, 'đv'))
        d_col.metric('Lượng đặt đã lưu', number(picked.Orders, 0, 'đv'))
        st.caption(
            f'Cơ sở tồn kho = {number(picked.inventory_base, 2)} đv → Mục tiêu = {number(picked.target_inventory, 2)} đv · '
            f'Dự báo H1: {number(picked.forecast_h1, 2)} | H2: {number(picked.forecast_h2, 2)} | H3: {number(picked.forecast_h3, 2)} đv · '
            f'Nhận hàng tuần {pd.Timestamp(picked.arrival_week):%d/%m/%Y}.'
        )
        st.caption('Tồn dự kiến ngay trước khi nhận đơn mới: ' + number(picked.projected_before_receipt, 2, 'đv')
                   + ' · Thiếu ước tính trong lead time: ' + number(picked.projected_lead_lost, 2, 'đv')
                   + '. Đây là dự tính theo forecast, không thay thế cơ sở tồn của chính sách.')
        with st.expander('Công thức và đối chiếu chi tiết'):
            st.info('Công thức chính sách: ' + str(picked.policy_formula_vi))
            st.write(picked.reason_vi)
            st.caption(
                'Order-up-to dùng tồn hiện tại + toàn bộ hàng đang về làm cơ sở; không dùng tồn dự kiến thay thế. '
                'Benchmark làm tròn theo quy tắc gốc; các policy còn lại dùng làm tròn lên.'
            )

    if (selected.projected_lead_lost.gt(0) | selected.shortage_risk_units.gt(0)).any():
        st.warning('Một số sản phẩm có nguy cơ thiếu hàng theo dự báo. Đây là ước tính, không phải nhu cầu mất đã được xác nhận.')

    # VN2 requires ALL real template pairs, even when the visible table is filtered.
    download_orders(full, stamp, prefix)


def orders() -> None:
    stamp, scope = context()
    meta = st.session_state.get('ri_top_meta') or model_picker(stamp, 'ge_orders_model', 'EXP02')
    order_detail(stamp, scope, meta)
    with st.expander('Các chính sách khác đã thực nghiệm', key='ge_policies', on_change='rerun') as policies:
        if policies.open:
            other = model_picker(stamp, 'ge_other_policy', 'EXP07', include_all=True)
            order_detail(stamp, scope, other, prefix='ge_other')
    with st.expander('Mô phỏng What-if trên lịch sử', key='ge_whatif', on_change='rerun') as advanced:
        if advanced.open:
            st.caption('Thử kịch bản riêng trên lịch sử; không sửa đơn, kết quả Official Test hoặc huấn luyện lại mô hình.')
            runpy.run_path(str(Path(__file__).resolve().parents[1] / 'pages/views/whatif.py'))
