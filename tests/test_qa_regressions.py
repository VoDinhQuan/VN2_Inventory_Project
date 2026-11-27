"""Adversarial Phase11 regressions: no frozen corpus mutations or replacement data."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import pytest

from src.config import ROOT,KEYS
from src.qa import AuditError,strict_journal,compare_observations,validate_frozen_training_config
from src.experiment_tracking import append_event
from src.data_loader import week_date
from src.feature_panel_v2 import feature_panel
from src.feature_pipeline import FeaturePipeline
from src.inventory_engine import InventoryConfig,InventoryEngine
from src.inventory_state import InventoryState
from src.baselines import forecast
from src.models.quantile_model import rearrange
from src.metrics import metrics
from src.database import connect
from dashboard.services import data


def test_empty_scoped_frame_does_not_crash():
    frame=data.select(pd.DataFrame(),{'store':0,'product':126},None)
    assert frame.empty


@pytest.fixture
def journal(tmp_path):
    template=pd.DataFrame({'Store':[1],'Product':[2],'0':[0]})
    for week in range(1,9):
        hashes={}
        if week<=6:
            f=tmp_path/'orders/E'/f'Week {week} - {week_date(week)} - Order.csv'
            f.parent.mkdir(parents=True,exist_ok=True);template.rename(columns={'0':'Orders'}).to_csv(f,index=False)
            from src.data_audit import sha256
            hashes={'E':sha256(f)}
        append_event(tmp_path,{'event':'decisions_committed','week':week,'order_hashes':hashes})
        append_event(tmp_path,{'event':'week_revealed_and_simulated','week':week,'date':week_date(week)})
    append_event(tmp_path,{'event':'run_completed','parity_passed':True})
    append_event(tmp_path,{'event':'all_stages_completed'})
    return tmp_path,template


def _rewrite_chain(path,events):
    file=path/'events.jsonl';file.unlink()
    for event in events:
        append_event(path,{k:v for k,v in event.items() if k not in {'time','hash','previous_hash'}})


def test_strict_journal_rejects_missing_orders_even_valid_hash_chain(journal):
    path,template=journal
    assert strict_journal(path,{'E'},template)['submission_files_verified']==6
    events=[json.loads(s) for s in (path/'events.jsonl').read_text().splitlines()]
    events[0]['order_hashes']={};_rewrite_chain(path,events)
    with pytest.raises(AuditError,match='Incomplete'):strict_journal(path,{'E'},template)


def test_strict_journal_rejects_extra_tail_order_and_wrong_date(journal):
    path,template=journal
    extra=path/'orders/E/Week 7 - 2024-05-27 - Order.csv';extra.write_text('Store,Product,Orders\n1,2,1\n')
    with pytest.raises(AuditError,match='outside'):strict_journal(path,{'E'},template)
    extra.unlink()
    events=[json.loads(s) for s in (path/'events.jsonl').read_text().splitlines()]
    events[1]['date']='2024-04-22';_rewrite_chain(path,events)
    with pytest.raises(AuditError,match='business week'):strict_journal(path,{'E'},template)


@pytest.mark.parametrize('method',['raw','mask'])
@pytest.mark.parametrize('scaling',[False,True])
def test_missing_adi_v2_matches_reference_and_is_future_safe(method,scaling):
    f=pd.DataFrame({'Store':[1]*14,'Product':[2]*14,'date':pd.date_range('2024-01-01',periods=14,freq='W-MON'),
                    'sales':[1.,None,0.,2.,0.,1.,2.,0.,4.,0.,3.,2.,1.,7.],'in_stock':[True]*14})
    for c in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']:f[c]=1
    origin=f.date.iloc[8]
    actual=feature_panel(f,method,scaling)
    actual=actual.loc[actual.forecast_origin.eq(origin)&actual.horizon.eq(1)]
    expected=FeaturePipeline({'method':method,'scaling':scaling}).inference(f,origin)
    assert actual.adi_asof.isna().all() and expected.adi_asof.isna().all()
    mutated=f.copy();mutated.loc[mutated.date.gt(origin),'sales']=999
    changed=feature_panel(mutated,method,scaling)
    changed=changed.loc[changed.forecast_origin.eq(origin)&changed.horizon.eq(1)]
    features=[c for c in actual if not c.startswith('target_') and c not in ['sample_weight']]
    pd.testing.assert_frame_equal(actual[features].reset_index(drop=True),changed[features].reset_index(drop=True))


def test_training_config_guard_prevents_recording_ignored_seed():
    import yaml
    config=yaml.safe_load((ROOT/'configs/models/experiment.yaml').read_text())
    validate_frozen_training_config(config)
    config['seed']=123
    with pytest.raises(AuditError,match='seed'):validate_frozen_training_config(config)


def test_zero_history_short_series_and_zero_wape():
    for model in ['naive','ma_4','ma_26','croston','sba','ets_ann']:
        assert not forecast(np.zeros((1,1)),model).any()
    with pytest.raises(ValueError):forecast(np.zeros((1,3)),'seasonal_naive')
    with pytest.raises(ValueError):forecast(np.array([[np.nan,0.]]),'naive')
    result=metrics(pd.DataFrame({'actual':[0.,0.],'prediction':[0.,1.],'mase_scale':[0.,0.]}))
    assert np.isnan(result['WAPE']) and np.isnan(result['MASE']) and result['valid_mase_count']==0
    fixed,n=rearrange(np.array([[4.,2.,3.]]));assert n==1 and fixed.tolist()==[[2.,3.,4.]]


def test_independent_lead_time_off_by_one_sentinel_and_no_backorders():
    index=pd.MultiIndex.from_tuples([(1,2)],names=KEYS)
    quantity=lambda n:pd.Series([n],index=index,dtype='int64')
    state=InventoryState(0,quantity(0));engine=InventoryEngine(InventoryConfig(horizon=4,last_order_week=2,score_start=1))
    lost=[];received=[]
    for week in range(1,5):
        state,row=engine.step(state,quantity(3),quantity(5 if week==1 else 0))
        received.append(int(row.Receipts.iloc[0]));lost.append(int(row['Missed Sales'].iloc[0]))
    assert received==[0,0,5,0]  # Mutant L-1 would be [0,5,0,0], and must not pass.
    assert lost==[3,3,0,1] and state.on_hand.iloc[0]==0
    assert received!=[0,5,0,0]


def test_count_preserving_database_edit_is_rejected(tmp_path):
    import sqlite3
    c=sqlite3.connect(':memory:')
    c.executescript('CREATE TABLE WeeklySales(store_id,product_id,week_start,units);CREATE TABLE StockAvailability(store_id,product_id,week_start,in_stock);')
    c.execute("INSERT INTO WeeklySales VALUES(1,2,'2024-01-01',0)")
    c.execute("INSERT INTO StockAvailability VALUES(1,2,'2024-01-01',1)")
    expected=pd.DataFrame({'store_id':[1],'product_id':[2],'week_start':['2024-01-01'],'units':[0],'in_stock':[1]})
    compare_observations(c,expected)
    c.execute('UPDATE WeeklySales SET units=99')
    assert c.execute('SELECT COUNT(*) FROM WeeklySales').fetchone()[0]==1
    with pytest.raises(AuditError):compare_observations(c,expected)
    c.close()
