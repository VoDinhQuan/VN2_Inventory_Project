"""Regression checks on actual Antigravity views and the retained data services."""
from datetime import date
import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from dashboard.services import data, graduation, decisions
from dashboard.graduation.professional import number
from src.config import ROOT


@pytest.fixture
def captured_html(monkeypatch):
    bodies = []
    original = st.html
    def record(body, *args, **kwargs):
        if isinstance(body, str):
            bodies.append(body)
        return original(body, *args, **kwargs)
    monkeypatch.setattr(st, 'html', record)
    return bodies


def screen():
    return AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'), default_timeout=90).run()


def test_history_scope_and_notice_follow_real_filters(captured_html):
    app = screen()
    app.switch_page('graduation_pages/analysis.py').run()
    app.selectbox(key='ge_store').select(0).run()
    app.date_input(key='ge_dates').set_value((date(2022,1,3),date(2022,2,28))).run()
    pairs = data.pairs(data.ready()).loc[lambda f:f.store_id.eq(0)]
    assert any(f'{len(pairs)} cặp đang lọc' in body for body in captured_html)
    notice = next(b for b in reversed(captured_html) if 'ri-notice-row' in b and '<style>' not in b)
    assert '03/01/2022' in notice and '28/02/2022' in notice
    assert 'Lịch sử đang xem' in notice and '2021' not in notice
    assert not app.exception and not app.error


def test_chart_has_meaningful_alt_and_no_empty_alt_warning(caplog):
    app = screen()
    assert not app.exception and not app.error
    assert 'alt` was empty' not in caplog.text
    plots = list(app.get('plotly_chart'))
    assert plots and all(str(p.proto.alt).strip() for p in plots)
    assert any('dự báo H3' in str(p.proto.alt) for p in plots)


def test_partial_actual_is_not_reported_as_zero(monkeypatch, captured_html):
    original = data.forecasts_for_sku
    def partial(*args, **kwargs):
        frame = original(*args, **kwargs).copy()
        first = frame.forecast_origin.min()
        frame.loc[frame.forecast_origin.eq(first) & frame.horizon.eq(1), 'actual'] = np.nan
        return frame
    monkeypatch.setattr(data,'forecasts_for_sku',partial)
    app = screen()
    app.switch_page('graduation_pages/forecast.py').run()
    assert not app.exception and not app.error
    assert any('actual hậu kiểm đủ 3 tuần: — đv' in body for body in captured_html)


def test_model_choices_persist_by_page_and_orders_keep_projected_inventory():
    app = screen()
    rid = graduation.run_id(data.ready(),'EXP03')
    app.selectbox(key='ra_overview_model').select(rid).run()
    app.switch_page('graduation_pages/forecast.py').run()
    assert app.selectbox(key='ge_forecast_model').value != rid
    app.switch_page('graduation_pages/overview.py').run()
    assert app.selectbox(key='ra_overview_model').value == rid
    app.switch_page('graduation_pages/orders.py').run()
    origin = (pd.Timestamp(app.selectbox(key='ge_order_week').value)-pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    trace = decisions.trace(data.ready(), app.selectbox(key='ge_orders_model').value, origin)
    first = trace.iloc[0]
    assert any('Tồn dự kiến ngay trước' in c.value and number(first.projected_before_receipt,2,'đv') in c.value
               for c in app.caption)
    assert not app.exception and not app.error


def test_incomplete_date_range_is_explained(caplog, monkeypatch):
    from streamlit.elements.lib import policies
    monkeypatch.setattr(policies, '_shown_default_value_warning', False)
    app = screen()
    assert app.selectbox(key='ge_store').proto.placeholder == 'Tất cả'
    assert app.selectbox(key='ge_product').proto.placeholder == 'Tất cả'
    app.date_input(key='ge_dates').set_value((date(2024,4,15),)).run()
    assert not app.exception and any('Chọn đủ ngày' in i.value for i in app.info)
    app.button(key='pro_reset').click().run()
    assert not app.exception and not app.error
    assert 'created with a default value' not in caplog.text
