"""AppTest interaction tests for all 12 actual pages and real service-backed actions."""
from datetime import date
from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest
from src.config import ROOT


@pytest.fixture
def app():
    return AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=90).run()


@pytest.mark.parametrize('page',sorted(p.stem for p in (ROOT/'dashboard/pages/views').glob('*.py')))
def test_all_pages_render_without_errors(app,page):
    app.switch_page(f'pages/views/{page}.py').run()
    assert not app.exception and not app.error
    assert len(app.title)==1


def test_shared_store_product_filters_and_run_switch(app):
    app.selectbox(key='scope_store').select(61).run()
    app.selectbox(key='scope_product').select(124).run()
    assert app.metric[0].value=='1' and app.metric[1].value=='1' and app.metric[2].value=='1'
    assert app.session_state['scope']['store']==61
    app.switch_page('pages/views/forecast.py').run()
    assert app.session_state['scope']['store']==61 and app.session_state['scope']['product']==124
    assert not app.exception and not app.error
    app.selectbox(key='scope_product').select(None).run()
    app.selectbox(key='scope_store').select(None).run()
    # Select by underlying value rather than translated label.
    run=app.session_state['scope']['run_id'].rsplit('/',1)[0]+'/EXP03'
    app.selectbox(key='scope_run').select(run).run()
    app.switch_page('pages/views/overview.py').run()
    values={x.label:x.value for x in app.metric}
    assert values['Tổng chi phí']=='4.012,4 EUR'
    assert not app.exception and not app.error


def test_empty_state_and_date_scope(app):
    app.date_input(key='scope_dates').set_value((date(2021,4,12),date(2021,5,3))).run()
    assert not app.exception and not app.error and len(app.info)>0
    app.switch_page('pages/views/orders.py').run()
    assert not app.exception and not app.error and len(app.info)>0


def test_whatif_submit_recomputes_and_marks_stale(app):
    app.switch_page('pages/views/whatif.py').run()
    app.number_input(key='whatif_holding').set_value(.4)
    app.selectbox(key='whatif_lead').select(3)
    app.selectbox(key='whatif_policy').select('safety_stock')
    app.number_input(key='whatif_safety').set_value(.5)
    app.button(key='run_whatif').click().run(timeout=90)
    assert not app.exception and not app.error and len(app.success)>0
    result=app.session_state['whatif_result']
    assert result['candidate']['config']['holding_cost']==.4
    assert result['candidate']['config']['lead_time']==3
    assert result['candidate']['config']['safety_factor']==.5
    assert result['candidate']['scope']=='historical_what_if_not_official'
    app.selectbox(key='scope_store').select(61).run()
    assert any('Bộ lọc đã đổi' in x.value for x in app.info)


def test_grid_and_checksum_buttons_work(app):
    app.selectbox(key='scope_store').select(0).run()
    app.selectbox(key='scope_product').select(126).run()
    app.switch_page('pages/views/policies.py').run()
    app.button(key='policy_grid').click().run(timeout=90)
    assert not app.exception and not app.error
    assert len(app.session_state['grid_result'][1])==5
    app.switch_page('pages/views/quality.py').run()
    app.button(key='validate_sources').click().run(timeout=90)
    assert not app.exception and not app.error and len(app.success)>0


def test_missing_database_shows_actionable_error(tmp_path,monkeypatch):
    monkeypatch.setenv('VN2_DB_PATH',str(tmp_path/'missing.sqlite3'))
    app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=90).run()
    assert not app.exception and any('Chưa có database' in x.value for x in app.error)
