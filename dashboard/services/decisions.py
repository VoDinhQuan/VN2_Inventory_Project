"""Rebuild explanations from as-of data and verify against immutable submitted orders."""
import json
import threading
import numpy as np
import pandas as pd
import streamlit as st
from src.config import KEYS,HISTORY_END
from src.config import ROOT
from src.data_audit import sha256
from src.inventory_state import InventoryState
from src.policies import PolicySpec, decide, project_inventory
from src.policies.official_benchmark import OfficialBenchmark
from scripts.run_official_test import FrozenForecaster
from . import data


def _index(stamp: data.Revision) -> pd.MultiIndex:
    return pd.MultiIndex.from_frame(data.pairs(stamp)[['store_id','product_id']].rename(columns={'store_id':'Store','product_id':'Product'}))


def asof_history(stamp: data.Revision, origin: str) -> pd.DataFrame:
    """Cut raw observations before handing them to any explanatory inference."""
    frame=data.observations(stamp,include_test=True)
    frame=frame.loc[frame.week_start.le(pd.Timestamp(origin))].copy()
    frame=frame.merge(data.pairs(stamp),on=['store_id','product_id'],validate='many_to_one')
    frame=frame.rename(columns={'store_id':'Store','product_id':'Product','week_start':'date','units':'sales',
        'product_group':'ProductGroup','division':'Division','department':'Department','department_group':'DepartmentGroup',
        'store_format':'StoreFormat','format_code':'Format'})
    frame['sales']=frame.sales.astype('Int64');frame['in_stock']=frame.in_stock.astype('boolean')
    frame['split']=np.where(frame.date.le(pd.Timestamp(HISTORY_END)),'historical','official_revealed')
    return frame


@st.cache_resource(max_entries=2,show_spinner=False)
def _predictor(stamp: data.Revision):
    """One immutable-snapshot forecaster with a lock around mutable inference caches."""
    assets=data.query("SELECT relative_path,sha256 FROM Artifacts WHERE kind='model' AND relative_path LIKE '%_final.joblib'",(),stamp)
    if assets.empty or any(sha256(ROOT/r.relative_path)!=r.sha256 for r in assets.itertuples(index=False)):
        raise ValueError('Checksum final model không khớp registry; không thực hiện inference.')
    return FrozenForecaster(_index(stamp)),threading.Lock()


def state_at(stamp: data.Revision, run_id: str, origin: str) -> InventoryState:
    index=_index(stamp);week=int((pd.Timestamp(origin)-pd.Timestamp(HISTORY_END)).days//7)
    if week==0:
        rows=data.query('SELECT * FROM RawInitialStates WHERE as_of_week=?',(origin,),stamp).rename(columns={'store_id':'Store','product_id':'Product'}).set_index(KEYS).reindex(index)
        return InventoryState(0,rows.end_inventory,{1:rows.transit_w1,2:rows.transit_w2})
    rows=data.query('SELECT * FROM InventoryStates WHERE run_id=? AND as_of_week=?',(run_id,origin),stamp).rename(columns={'store_id':'Store','product_id':'Product'}).set_index(KEYS).reindex(index)
    pipeline=data.query('SELECT * FROM InventoryPipeline WHERE run_id=? AND as_of_week=?',(run_id,origin),stamp)
    pending={}
    for arrival,g in pipeline.groupby('arrival_week'):
        key=int((pd.Timestamp(arrival)-pd.Timestamp(HISTORY_END)).days//7)
        pending[key]=g.rename(columns={'store_id':'Store','product_id':'Product'}).set_index(KEYS).quantity.reindex(index)
    return InventoryState(week,rows.end_inventory,pending)


@st.cache_data(ttl=900,max_entries=24,show_spinner=False)
def trace(stamp: data.Revision, run_id: str, origin: str) -> pd.DataFrame:
    """Return exact policy arithmetic; fail rather than show a misleading reconstruction."""
    meta=data.run(stamp,run_id);state=state_at(stamp,run_id,origin)
    point=data.forecasts(stamp,run_id)
    point=point.loc[point.forecast_origin.eq(pd.Timestamp(origin))&point['quantile'].eq(-1)]
    f=point.pivot(index=['store_id','product_id'],columns='horizon',values='prediction')
    f.index.names=KEYS;forecast=f.reindex(state.index)[[1,2,3]].to_numpy()
    if not np.isfinite(forecast).all():raise ValueError('Không đủ H1–H3 cho forecast origin này.')
    params=json.loads(meta['parameters_json'])
    if meta['policy_name']=='official':
        history=asof_history(stamp,origin)
        sales=history.pivot(index=KEYS,columns='date',values='sales').reindex(state.index).astype(float)
        flags=history.pivot(index=KEYS,columns='date',values='in_stock').reindex(state.index)
        master=history.drop_duplicates(KEYS).set_index(KEYS).reindex(state.index)
        benchmark=OfficialBenchmark();orders=benchmark(sales,flags,master,state)
        projected,lost=project_inventory(state,forecast)
        decisions=pd.DataFrame({'on_hand':state.on_hand,'pipeline':state.inventory_position()-state.on_hand,
            'inventory_position':state.inventory_position(),'forecast_h1':forecast[:,0],'forecast_h2':forecast[:,1],
            'forecast_h3':forecast[:,2],'projected_before_receipt':projected,'projected_lead_lost':lost,
            'target_inventory':benchmark.last_target,'inventory_base':state.inventory_position(),'Orders':orders,
            'shortage_risk_units':np.maximum(forecast[:,2]-projected-orders.to_numpy(),0)},index=state.index)
        rounding='round của benchmark gốc'
    else:
        if meta['flags_mode']=='frozen_week0':
            predictor,lock=_predictor(stamp)
            with lock:
                quantiles,_=predictor.quantiles(asof_history(stamp,origin),'frozen_week0')
        else:
            source=meta['source_run_id']+'/EXP08'
            q=data.forecasts(stamp,source)
            q=q.loc[q.forecast_origin.eq(pd.Timestamp(origin))&q['quantile'].gt(0)]
            quantiles={}
            for level,g in q.groupby('quantile'):
                matrix=g.pivot(index=['store_id','product_id'],columns='horizon',values='prediction');matrix.index.names=KEYS
                quantiles[float(level)]=matrix.reindex(state.index)[[1,2,3]].to_numpy()
        spec=PolicySpec(meta['policy_name'],float(params.get('coverage',3)),float(params.get('safety_factor',0)),float(params.get('quantile',.9)))
        decisions=decide(spec,state,forecast,quantiles);rounding='ceil'
    decision_week=(pd.Timestamp(origin)+pd.Timedelta(weeks=1)).strftime('%Y-%m-%d')
    saved=data.query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?',(run_id,decision_week),stamp)
    saved=saved.rename(columns={'store_id':'Store','product_id':'Product'}).set_index(KEYS).quantity.reindex(state.index)
    if not np.array_equal(decisions.Orders.to_numpy(),saved.to_numpy()):
        raise ValueError('Trace không khớp submission đã lưu; không xuất kết quả tái dựng.')
    decisions['reason_vi']=[f'Cơ sở {base:.2f}; mục tiêu {target:.2f}; {rounding}(max(mục tiêu − cơ sở, 0)) → {int(order)} đơn vị.'
        for base,target,order in zip(decisions.inventory_base,decisions.target_inventory,decisions.Orders)]
    decisions['forecast_origin']=origin
    decisions['arrival_week']=(pd.Timestamp(origin)+pd.Timedelta(weeks=3)).strftime('%Y-%m-%d')
    return decisions.reset_index().rename(columns={'Store':'store_id','Product':'product_id'})
