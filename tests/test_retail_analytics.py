"""Independent calculations and real UI actions for the analytics upgrade."""
from datetime import date

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.graduation.professional import number
from dashboard.services import data, graduation, professional
from src.config import ROOT


def test_benchmark_delta_negative_zero_and_missing_reference():
    frame = pd.DataFrame({'run_id': ['r0', 'r1'], 'experiment_id': ['EXP01', 'EXP02'],
                          'model_name': ['reference', 'candidate'], 'total_cost': [100., 125.]})
    board, saving = professional.benchmark_comparison(frame, 'r1')
    assert saving == pytest.approx(-.25)
    assert board.run_id.tolist() == ['r0', 'r1']
    assert len(professional.benchmark_comparison(frame, 'r0')[0]) == 1
    frame.loc[0, 'total_cost'] = 0
    assert np.isnan(professional.benchmark_comparison(frame, 'r1')[1])
    assert professional.benchmark_comparison(frame.iloc[1:], 'r1')[0].empty


def test_historical_rankings_use_supplied_observations_and_keep_zero():
    history = pd.DataFrame({'store_id': [0, 0, 1, 1], 'product_id': [3, 4, 3, 9],
                            'units': [2, 5, 4, 0]})
    products, stores = professional.historical_rankings(history)
    assert list(zip(products.product_id, products.units)) == [('3', 6), ('4', 5), ('9', 0)]
    assert list(zip(stores.store_id, stores.units)) == [('0', 7), ('1', 4)]
    scoped, _ = professional.historical_rankings(history.loc[history.store_id.eq(1)])
    assert scoped.units.sum() == 4


def test_positive_order_view_does_not_mutate_submission_input():
    original = pd.DataFrame({'Orders': [0, 2, 0, 7]})
    subset = professional.filter_order_candidates(original, True)
    assert subset.Orders.tolist() == [2, 7]
    subset.loc[1, 'Orders'] = 99
    assert original.Orders.tolist() == [0, 2, 0, 7]
    assert professional.filter_order_candidates(original.iloc[[0]], True).empty


def test_runtime_aggregation_excludes_shared_cost_and_missing_artifact(monkeypatch):
    raw = pd.DataFrame({'experiment': ['EXP01', 'EXP01', 'EXP02', '__shared_quantile__'],
                        'week': [1, 2, 1, 1], 'seconds': [.25, .75, 2., 99.]})
    monkeypatch.setattr(data, 'official_run_dir', lambda: 'sandbox')
    monkeypatch.setattr(data, 'csv', lambda _: raw)
    result = professional.replay_runtime().set_index('experiment_id')
    assert result.loc['EXP01', 'decision_runtime_s'] == 1
    assert result.loc['EXP01', 'decision_count'] == 2
    assert result.loc['EXP02', 'decision_runtime_s'] == 2
    assert '__shared_quantile__' not in result.index
    monkeypatch.setattr(data, 'csv', lambda _: pd.DataFrame())
    assert professional.replay_runtime().empty


@pytest.fixture(scope='module')
def screen():
    return AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'), default_timeout=90).run()


def test_overview_candidate_metrics_reconcile_sql(screen):
    screen.switch_page('graduation_pages/overview.py').run()
    stamp = data.ready()
    rid = graduation.run_id(stamp, 'EXP03')
    screen.selectbox(key='ra_overview_model').select(rid).run()
    meta = data.run(stamp, rid)
    row = data.query('SELECT SUM(holding_cost+shortage_cost) AS cost, '
                     '1.0*SUM(served)/SUM(demand) AS fill FROM SimulationResults '
                     'WHERE run_id=? AND week_start BETWEEN ? AND ?',
                     (rid, meta['score_start'], meta['score_end']), stamp).iloc[0]
    metrics = {m.label: m.value for m in screen.metric}
    assert metrics['Chi phí tồn kho'] == number(row['cost'], 1, 'EUR')
    assert metrics['Mức độ phục vụ'] == number(row['fill']*100, 1, '%')
    assert not screen.exception and not screen.error


def test_history_total_and_scope_are_real(screen):
    screen.switch_page('graduation_pages/analysis.py').run()
    screen.selectbox(key='ge_store').select(0).run()
    stamp = data.ready()
    units = data.query("SELECT SUM(units) AS units FROM WeeklySales WHERE store_id=0 AND split='historical'", (), stamp).iloc[0].units
    assert {m.label: m.value for m in screen.metric}['Tổng lượng bán'] == number(units, 0, 'đv')
    screen.button(key='pro_reset').click().run()


def test_inventory_snapshot_cost_components_and_fill(screen):
    screen.switch_page('graduation_pages/inventory.py').run()
    stamp = data.ready()
    rid = screen.selectbox(key='ge_inventory_model').value
    week = screen.selectbox(key='ge_inventory_week').value
    row = data.query('SELECT SUM(holding_cost) AS holding, SUM(shortage_cost) AS shortage, '
                     '1.0*SUM(served)/SUM(demand) AS fill, SUM(lost_sales>0) AS count '
                     'FROM SimulationResults WHERE run_id=? AND week_start=?', (rid, week), stamp).iloc[0]
    values = {m.label: m.value for m in screen.metric}
    assert values['Chi phí lưu kho'] == number(row.holding, 1, 'EUR')
    assert values['Chi phí thiếu hàng'] == number(row.shortage, 1, 'EUR')
    assert values['Mức phục vụ tuần'] == number(row['fill']*100, 1, '%')
    assert values['Cặp thiếu hàng'] == number(row['count'])
    assert not screen.exception and not screen.error


def test_only_positive_orders_empty_and_reset(screen):
    screen.switch_page('graduation_pages/orders.py').run()
    screen.checkbox(key='ge_only_positive').check().run()
    frame = next(d.value for d in screen.dataframe if 'Orders' in d.value)
    assert not frame.empty and frame.Orders.gt(0).all()
    values = {m.label: m.value for m in screen.metric}
    assert values['Tổng đề xuất đặt'] == number(frame.Orders.sum(), 0, 'đv')
    screen.text_input(key='ge_search').set_value('missing SKU').run()
    assert not screen.exception and any('Không tìm thấy' in n.value for n in screen.info)
    screen.text_input(key='ge_search').set_value('').run()
    screen.checkbox(key='ge_only_positive').uncheck().run()
    assert not screen.exception and not screen.error


def test_advanced_runtime_and_comparison_without_score_weeks(screen):
    screen.switch_page('graduation_pages/compare.py').run()
    screen.session_state['ra_runtime'] = True
    screen.run()
    assert not screen.exception and not screen.error
    assert any('decision_runtime_s' in d.value for d in screen.dataframe)
    screen.date_input(key='ge_dates').set_value((date(2021,4,12), date(2021,5,3))).run()
    assert any('Không có kết quả' in n.value for n in screen.info)
    screen.button(key='pro_reset').click().run()
