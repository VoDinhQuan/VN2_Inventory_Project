"""Business scope/export regressions and actual six-page Streamlit execution."""
from datetime import date
from io import BytesIO
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from dashboard.services import data, decisions
from dashboard.services import graduation as service
from dashboard.utils.exports import vn2_csv
from src.config import ROOT


@pytest.fixture(scope='module')
def stamp():return data.ready()


@pytest.fixture(scope='module')
def app():
    return AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'),default_timeout=90).run()


@pytest.mark.parametrize('page',['overview','analysis','forecast','compare','inventory','orders'])
def test_all_six_pages_render(app,page):
    app.switch_page(f'graduation_pages/{page}.py').run(timeout=90)
    assert not app.exception and not app.error
    if page=='overview':assert len(app.metric)==4
    if page=='orders':assert 'Order = ceil' in app.info[0].value


def test_filters_dates_and_empty_state(app):
    app.switch_page('graduation_pages/analysis.py').run()
    app.selectbox(key='ge_store').select(0).run()
    options=app.selectbox(key='ge_product').options
    assert len(options)>1
    app.date_input(key='ge_dates').set_value((date(2024,4,15),date(2024,6,3))).run()
    assert not app.exception and not app.error and any('Không có dữ liệu lịch sử' in n.value for n in app.info)
    app.switch_page('graduation_pages/compare.py').run()
    assert not app.exception and not app.error and app.selectbox(key='ge_store').value==0
    app.date_input(key='ge_dates').set_value((date(2021,4,12),date(2021,5,3))).run()
    assert any('Không có kết quả' in n.value for n in app.info)
    app.selectbox(key='ge_store').select(None).run()
    app.date_input(key='ge_dates').set_value((date(2021,4,12),date(2024,6,3))).run()


def test_overview_reconciles_sql_and_no_fake_kpis(stamp):
    first,last=data.date_bounds(stamp);scope={'start':first,'end':last,'store':None,'product':None,'pair_keys':None}
    rows,summary=service.overview(stamp,scope)
    raw=data.query('SELECT SUM(holding_cost)+SUM(shortage_cost) AS cost, 1.0*SUM(served)/SUM(demand) AS fill FROM SimulationResults WHERE run_id=? AND week_start BETWEEN ? AND ?',
                   (service.run_id(stamp,'EXP01'),str(rows.week_start.min().date()),str(rows.week_start.max().date())),stamp).iloc[0]
    assert summary['total_cost']==pytest.approx(raw['cost'],abs=1e-9)
    assert summary['fill_rate']==pytest.approx(raw['fill'],abs=1e-12)
    comparison=service.comparison(stamp,scope)
    assert set(comparison.experiment_id)==set(data.catalog(stamp).experiment_id)
    assert set(service.REPRESENTATIVES)<=set(comparison.experiment_id)


def test_order_up_to_trace_and_full_template_csv(stamp):
    rid=service.run_id(stamp,'EXP02')
    week=data.query('SELECT MIN(decision_week) AS week FROM PurchaseOrders WHERE run_id=?',(rid,),stamp).iloc[0].week
    origin=str((pd.Timestamp(week)-pd.Timedelta(weeks=1)).date())
    full=decisions.trace(stamp,rid,origin)
    np.testing.assert_array_equal(full.Orders,np.ceil(np.maximum(full.target_inventory-full.inventory_base,0)).astype(int))
    exported=pd.read_csv(BytesIO(vn2_csv(full[['store_id','product_id','Orders']],data.pairs(stamp))))
    saved=data.query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?',(rid,week),stamp)
    matched=exported.merge(saved,left_on=['Store','Product'],right_on=['store_id','product_id'],validate='one_to_one')
    np.testing.assert_array_equal(matched.Orders,matched.quantity)
    assert len(exported)==len(data.pairs(stamp)) and exported.Orders.ge(0).all()


def test_missing_database_is_actionable(tmp_path,monkeypatch):
    monkeypatch.setenv('VN2_DB_PATH',str(tmp_path/'missing.sqlite3'))
    screen=AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'),default_timeout=90).run()
    assert not screen.exception and screen.error


def test_metric_zero_denominator():
    frame=pd.DataFrame({'quantile':[-1,-1],'actual':[0.,0.],'prediction':[0.,1.]})
    metrics=service.point_metrics(frame)
    assert np.isnan(metrics['WAPE']) and metrics['MAE']==.5


def test_advanced_whatif_is_real_historical_simulation(app):
    app.switch_page('graduation_pages/orders.py').run()
    app.session_state['ge_whatif']=True
    app.run(timeout=90)
    app.button(key='run_whatif').click().run(timeout=90)
    assert not app.exception and not app.error
    assert app.session_state['whatif_result']['candidate']['scope']=='historical_what_if_not_official'
    app.session_state['ge_whatif']=False


def test_advanced_explanations_use_real_assets(app):
    app.switch_page('graduation_pages/compare.py').run()
    app.session_state['ge_explain']=True;app.run(timeout=90)
    assert not app.exception and not app.error
    assert app.selectbox(key='ge_explain_model').value
    app.session_state['ge_explain']=False


def test_historical_whatif_accessible_without_official_orders(app):
    app.switch_page('graduation_pages/orders.py').run()
    app.date_input(key='ge_dates').set_value((date(2021,4,12),date(2023,6,5))).run()
    app.session_state['ge_whatif']=True;app.run()
    assert not app.exception and not app.error and app.button(key='run_whatif')
    app.session_state['ge_whatif']=False
    app.date_input(key='ge_dates').set_value((date(2021,4,12),date(2024,6,3))).run()


def test_simple_model_choices_and_advanced_policies(app):
    app.switch_page('graduation_pages/orders.py').run()
    assert len(app.selectbox(key='ge_orders_model').options)==len(service.REPRESENTATIVES)
    app.session_state['ge_policies']=True;app.run(timeout=90)
    assert len(app.selectbox(key='ge_other_policy').options)==len(data.catalog(data.ready()))
    assert not app.exception and not app.error
    app.session_state['ge_policies']=False
