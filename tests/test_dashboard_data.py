"""Real-data dashboard checks and independent arithmetic for historical scenarios."""
from dataclasses import replace
from io import BytesIO
import json
import zipfile
import numpy as np
import pandas as pd
import pytest
from dashboard.services import data
from dashboard.services.decisions import trace
from dashboard.services.scenarios import Scenario,simulate,_order
from dashboard.utils.exports import vn2_csv,report_zip
from src.inventory_state import InventoryState


@pytest.fixture(scope='module')
def stamp():return data.ready()


@pytest.fixture(scope='module')
def scope(stamp):
    return {'run_id':data.catalog(stamp).iloc[0].run_id,'store':None,'product':None,'start':'2021-04-12','end':'2024-06-03'}


def test_real_kpis_match_database_artifacts(stamp,scope):
    summary=data.summarize(data.score_rows(stamp,scope['run_id'],scope))
    assert summary['total_cost']==pytest.approx(4334)
    assert summary['holding_cost']==pytest.approx(3256)
    assert summary['shortage_cost']==pytest.approx(1078)
    assert summary['fill_rate']==pytest.approx(9438/10516)
    comparison=data.comparison(stamp,scope).set_index('experiment_id')
    assert comparison.loc['EXP03','total_cost']==pytest.approx(4012.4)
    assert comparison.loc['EXP06S','total_cost']==pytest.approx(4065.)


def test_filters_and_demand_weighted_service(stamp,scope):
    filtered={**scope,'store':61,'product':124,'start':'2024-04-29','end':'2024-05-06'}
    rows=data.score_rows(stamp,scope['run_id'],filtered)
    assert len(rows)==2 and rows.store_id.eq(61).all() and rows.product_id.eq(124).all()
    summary=data.summarize(rows)
    assert summary['fill_rate']==rows.served.sum()/rows.demand.sum()
    assert data.select(data.observations(stamp),{**scope,'start':'2024-04-15'}).empty
    assert data.observations(stamp).week_start.max()==pd.Timestamp('2024-04-08')


def test_forecast_metrics_independent_values_and_zero_denominator():
    frame=pd.DataFrame({'horizon':[1,1,1],'quantile':[-1.,-1.,-1.],'actual':[0.,2.,4.],'prediction':[1.,2.,2.]})
    m=data.forecast_metrics(frame).iloc[0]
    assert m.MAE==1 and m.RMSE==pytest.approx(np.sqrt(5/3)) and m.WAPE==.5 and m.Bias==pytest.approx(-1/3)
    frame.actual=0
    assert np.isnan(data.forecast_metrics(frame).iloc[0].WAPE)


@pytest.mark.parametrize('origin',['2024-04-08','2024-05-13'])
@pytest.mark.parametrize('experiment',['EXP01','EXP03','EXP06S','EXP07','EXP08','EXP08N','EXP10','EXP11'])
def test_order_trace_parity_and_full_export(stamp,scope,experiment,origin):
    rid=scope['run_id'].rsplit('/',1)[0]+'/'+experiment
    rows=trace(stamp,rid,origin)
    assert len(rows)==599 and rows.Orders.ge(0).all()
    exported=vn2_csv(rows[['store_id','product_id','Orders']].rename(columns={'Orders':'quantity'}),data.pairs(stamp))
    frame=pd.read_csv(BytesIO(exported))
    assert list(frame)==['Store','Product','Orders'] and len(frame)==599
    decision=(pd.Timestamp(origin)+pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    expected=data.query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?',(rid,decision),stamp)
    actual=frame.rename(columns={'Store':'store_id','Product':'product_id','Orders':'quantity'})
    pd.testing.assert_frame_equal(actual.sort_values(['store_id','product_id']).reset_index(drop=True),expected.sort_values(['store_id','product_id']).reset_index(drop=True))
    with pytest.raises(ValueError):vn2_csv(rows.head(1).rename(columns={'Orders':'quantity'}),data.pairs(stamp))


def test_export_provenance_is_real_and_scope_labelled():
    archive=report_zip({'metrics':pd.DataFrame({'cost':[2.]})},{'scope':'historical_what_if_not_official','run_id':'unit-fixture'})
    with zipfile.ZipFile(BytesIO(archive)) as z:
        assert set(z.namelist())=={'metrics.csv','provenance.json'}
        assert json.loads(z.read('provenance.json'))['scope']=='historical_what_if_not_official'


def test_candidate_order_independent_arithmetic():
    index=pd.MultiIndex.from_tuples([(1,2)],names=['Store','Product'])
    state=InventoryState(0,pd.Series([3],index=index),{1:pd.Series([2],index=index),2:pd.Series([1],index=index)})
    past=np.full((1,26),2.)
    # Position 3+2+1=6; target 4*2=8 -> order 2.
    assert _order(state,past,Scenario(coverage=4)).iloc[0]==2
    # Before new arrival at H3: max(3+2-2,0)=3; max(3+1-2,0)=2.
    # Projected target coverage3*2=6; base2 -> order4, no negative backlog.
    assert _order(state,past,Scenario(policy='projected',coverage=3)).iloc[0]==4


def test_real_scenario_cost_changes_and_future_perturbation(stamp,scope):
    history=data.select(data.observations(stamp),{**scope,'store':0,'product':126})
    spec=Scenario()
    base=simulate(history,spec)
    expensive=simulate(history,replace(spec,holding_cost=.4))
    assert expensive['summary']['holding_cost']==pytest.approx(2*base['summary']['holding_cost'])
    assert expensive['records'].Orders.equals(base['records'].Orders)
    assert expensive['summary']['shortage_cost']==base['summary']['shortage_cost']
    perturbed=history.copy();last=perturbed.week_start.max();perturbed.loc[perturbed.week_start.eq(last),'units']+=10
    changed=simulate(perturbed,spec)
    before=base['records'].loc[base['records'].Date.lt(last),'Orders']
    assert before.equals(changed['records'].loc[changed['records'].Date.lt(last),'Orders'])
    assert base['scope']=='historical_what_if_not_official'


@pytest.mark.parametrize('lead',[1,2,3])
def test_compatible_warmup_and_no_backorders(stamp,scope,lead):
    history=data.select(data.observations(stamp),{**scope,'store':0,'product':126})
    result=simulate(history,Scenario(lead_time=lead))
    records=result['records']
    assert len(records)==8 and records['End Inventory'].ge(0).all()
    assert (records['Start Inventory']-records.Sales).eq(records['End Inventory']).all()
    assert result['warmup_weeks']==26
    future=history.copy();future.loc[future.index[-1],'week_start']=pd.Timestamp('2024-04-15')
    with pytest.raises(ValueError,match='Official Test'):simulate(future,Scenario())


def test_no_silent_missing_or_fractional_demand(stamp,scope):
    history=data.select(data.observations(stamp),{**scope,'store':0,'product':126}).astype({'units':'float64'})
    history.loc[history.index[0],'units']=np.nan
    with pytest.raises(ValueError):simulate(history,Scenario())
    history.loc[history.index[0],'units']=.5
    with pytest.raises(ValueError):simulate(history,Scenario())
