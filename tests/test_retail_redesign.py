"""Independent SQL and adversarial scope checks for the read-only redesign."""
from datetime import date

import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.services import data, graduation, retail
from src.config import ROOT


@pytest.mark.parametrize('horizon', [1, 2, 3])
@pytest.mark.parametrize('store,product', [(None, None), (0, 182)])
def test_overview_demand_matches_one_horizon_sql(horizon, store, product):
    stamp = data.ready()
    rid = graduation.run_id(stamp, 'EXP02')
    meta = data.run(stamp, rid)
    scope = {'store': store, 'product': product, 'start': '2021-04-12', 'end': '2024-06-03'}
    got = retail.demand_comparison(stamp, rid, scope, horizon)
    clauses = ['f.run_id=?', 'f.quantile=-1', 'f.horizon=?', 'f.target_week BETWEEN ? AND ?']
    params = [rid, horizon, meta['score_start'], meta['score_end']]
    if store is not None:
        clauses += ['f.store_id=?', 'f.product_id=?']
        params += [store, product]
    raw = data.query('SELECT f.store_id,f.product_id,f.target_week,f.prediction,s.units '
                     'FROM Forecasts f JOIN WeeklySales s ON s.store_id=f.store_id '
                     'AND s.product_id=f.product_id AND s.week_start=f.target_week WHERE '
                     + ' AND '.join(clauses), tuple(params), stamp)
    assert not raw.duplicated(['store_id','product_id','target_week']).any()
    expected = raw.groupby('target_week').agg(actual=('units','sum'), prediction=('prediction','sum'), n=('units','size'))
    np.testing.assert_allclose(got.actual, expected.actual, rtol=0, atol=1e-9)
    np.testing.assert_allclose(got.prediction, expected.prediction, rtol=0, atol=1e-9)
    np.testing.assert_array_equal(got.n_pairs, expected.n)
    assert got.n_pairs.sum() == len(raw)
    assert got.week_start.min() >= pd.Timestamp(meta['score_start'])


def test_historical_and_unavailable_tail_are_not_filled():
    stamp = data.ready(); rid = graduation.run_id(stamp,'EXP02')
    historical = {'start':'2021-04-12','end':'2024-04-08','store':None,'product':None}
    assert retail.demand_comparison(stamp,rid,historical).empty
    tail = {**historical,'start':'2024-06-03','end':'2024-06-03'}
    assert retail.demand_comparison(stamp,rid,tail,1).empty
    assert not retail.demand_comparison(stamp,rid,tail,3).empty
    with pytest.raises(ValueError): retail.demand_comparison(stamp,rid,tail,0)


def test_missing_actual_retains_coverage_and_rejects_duplicate_forecast(monkeypatch):
    raw = pd.DataFrame({'store_id':[0,0], 'product_id':[1,2], 'target_week':['2024-05-06']*2,
                        'prediction':[4.,6.], 'actual':[0.,np.nan]})
    monkeypatch.setattr(data,'run',lambda *a: {'score_start':'2024-04-29','score_end':'2024-06-03'})
    monkeypatch.setattr(data,'query',lambda *a:raw.copy())
    monkeypatch.setattr(data,'scoped_pairs',lambda *a:raw[['store_id','product_id']].copy())
    scope = {'start':'2024-04-29','end':'2024-06-03'}
    got = retail.demand_comparison(('sandbox',0,0),'r',scope)
    assert got.actual.tolist()==[0.] and got.prediction.tolist()==[4.]
    assert got.n_pairs.tolist()==[1] and got.expected_pairs.tolist()==[2]
    raw.loc[1,['store_id','product_id']]=[0,1]
    with pytest.raises(ValueError,match='SKU'):retail.demand_comparison(('sandbox',0,0),'r',scope)


def test_shared_filters_clear_invalid_product_and_new_chart_empty_state():
    app = AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'),default_timeout=90).run()
    pairs = data.pairs(data.ready())
    row = next(r for r in pairs.itertuples() if any(not pairs.loc[pairs.store_id.eq(s)].product_id.eq(r.product_id).any()
                                                  for s in pairs.store_id.unique()))
    other = next(s for s in pairs.store_id.unique() if not pairs.loc[pairs.store_id.eq(s)].product_id.eq(row.product_id).any())
    app.selectbox(key='ge_store').select(int(row.store_id)).run()
    app.selectbox(key='ge_product').select(int(row.product_id)).run()
    app.selectbox(key='ge_store').select(int(other)).run()
    assert app.selectbox(key='ge_product').value is None
    app.button(key='pro_reset').click().run()
    app.selectbox(key='ri_overview_horizon').select(1).run()
    app.date_input(key='ge_dates').set_value((date(2024,6,3),date(2024,6,3))).run()
    assert not app.exception and not app.error
    assert any('Chưa có actual' in item.value for item in app.info)
