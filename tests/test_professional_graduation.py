"""Independent numerical/UI rules for the professional presentation, no research writes."""
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from dashboard.services import data,graduation,professional
from dashboard.graduation.professional import number
from src.config import ROOT


def test_number_formatting_and_missing_values():
    assert number(1234.56,2)=='1.234,56'
    assert number(0)=='0' and number(float('nan'))=='—'


def test_separate_objectives_and_no_causal_insight():
    frame=pd.DataFrame({'experiment_id':['A','B'],'total_cost':[100.,120.],'fill_rate':[.7,.9]})
    lines=professional.comparison_insights(frame)
    assert 'A' in lines[0] and 'B' in lines[1] and 'đánh đổi' in lines[2]
    assert professional.comparison_insights(pd.DataFrame())==[]
    zero=frame.copy();zero['fill_rate']=float('nan')
    assert 'chưa xác định' in professional.comparison_insights(zero)[0]
    assert 'nan' not in professional.comparison_insights(zero)[0]


def test_status_rules_and_row_position():
    frame=pd.DataFrame({'lost_sales':[2,0,0],'demand':[3,0,4]})
    assert professional.inventory_status(frame).tolist()==['Có nhu cầu chưa đáp ứng','Không phát sinh nhu cầu','Đáp ứng đủ trong tuần']
    orders=pd.DataFrame({'projected_lead_lost':[1,0,0],'shortage_risk_units':[0,0,0],'Orders':[0,3,0]})
    assert professional.order_status(orders).tolist()==['Nguy cơ thiếu theo dự báo','Cần bổ sung','Chưa cần đặt thêm']
    assert professional.choose_row(frame,[1]).demand==0
    with pytest.raises(ValueError):professional.choose_row(frame,[9])


def test_terminal_forecast_not_zero_filled():
    stamp=data.ready();rid=graduation.run_id(stamp,'EXP02')
    end=data.query('SELECT MAX(as_of_week) AS week FROM InventoryStates WHERE run_id=?',(rid,),stamp).iloc[0].week
    assert professional.forecast_at_snapshot(stamp,rid,end).empty


def test_reset_forecast_cards_and_search_empty():
    app=AppTest.from_file(str(ROOT/'dashboard/graduation_app.py'),default_timeout=90).run()
    app.selectbox(key='ge_store').select(0).run()
    app.button(key='pro_reset').click().run()
    assert app.selectbox(key='ge_store').value is None
    app.switch_page('graduation_pages/forecast.py').run()
    assert not app.exception and not app.error
    origin=app.selectbox(key='ge_forecast_origin').value
    rid=app.selectbox(key='ge_forecast_model').value
    pair=app.selectbox(key='ge_forecast_pair').value
    frame=data.forecasts_for_sku(data.ready(),rid,*pair)
    expected=frame.loc[frame.forecast_origin.eq(pd.Timestamp(origin))&frame['quantile'].eq(-1)].sort_values('horizon')
    values={m.label:m.value for m in app.metric}
    for row in expected.itertuples():assert values[f'Dự báo sau {row.horizon} tuần']==number(row.prediction,2,'đv')
    app.switch_page('graduation_pages/orders.py').run()
    app.text_input(key='ge_search').set_value('impossible SKU').run()
    assert not app.exception and not app.error and any('Không tìm thấy' in n.value for n in app.info)


def test_comparison_metrics_reconcile_raw_score_window():
    stamp=data.ready();first,last=data.date_bounds(stamp)
    rows=graduation.comparison(stamp,{'start':first,'end':last,'store':None,'product':None,'pair_keys':None})
    for row in rows.itertuples():
        meta=data.run(stamp,row.run_id)
        raw=data.query('SELECT f.prediction,s.units AS actual FROM Forecasts f JOIN WeeklySales s ON s.store_id=f.store_id AND s.product_id=f.product_id AND s.week_start=f.target_week WHERE f.run_id=? AND f.quantile=-1 AND f.target_week BETWEEN ? AND ?',
                       (row.run_id,meta['score_start'],meta['score_end']),stamp)
        error=raw.prediction-raw.actual
        assert row.MAE==pytest.approx(error.abs().mean(),abs=1e-9)
        assert row.RMSE==pytest.approx(np.sqrt((error**2).mean()),abs=1e-9)
