"""Read-only, revision-aware cached queries. No model fitting or result writes."""
from pathlib import Path
import json
import sqlite3
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from src.config import ROOT, HISTORY_END
from src.database import connect, database_path, SCHEMA_PATH
from src.data_audit import sha256
from src.segmentation import series_statistics

Revision = tuple[str, int, int]


def revision() -> Revision:
    """Invalidate caches when the immutable DB snapshot is replaced."""
    path=database_path()
    if not path.is_file():
        raise FileNotFoundError('Chưa có database. Chạy scripts/init_database.py và scripts/import_results.py --include-validation.')
    stat=path.stat()
    return str(path),stat.st_mtime_ns,stat.st_size


@st.cache_data(ttl=900,max_entries=64,show_spinner=False)
def query(sql: str, params: tuple, stamp: Revision) -> pd.DataFrame:
    """Per-call read-only connection: no shared SQLite connection across threads."""
    with connect(stamp[0],readonly=True) as connection:
        return pd.read_sql_query(sql,connection,params=params)


def ready() -> Revision:
    stamp=revision()
    info=query('SELECT * FROM SchemaInfo',(),stamp)
    if len(info)!=1 or int(info.iloc[0].version)!=1 or info.iloc[0].schema_sha256!=sha256(SCHEMA_PATH):
        raise ValueError('Schema không tương thích. Kiểm tra database và database/schema.sql.')
    if catalog(stamp).empty:
        raise ValueError('Database chưa có thực nghiệm hoàn chỉnh. Chạy import_results.py trước.')
    return stamp


def catalog(stamp: Revision) -> pd.DataFrame:
    return query('''SELECT r.*,m.name AS model_name,p.name AS policy_name,p.parameters_json,
        a.sha256 AS manifest_sha256 FROM SimulationRuns r JOIN Models m ON m.model_id=r.primary_model_id
        JOIN InventoryPolicies p USING(policy_id) JOIN Artifacts a ON a.artifact_id=r.source_artifact_id
        WHERE r.scope='official_test' ORDER BY r.experiment_id''',(),stamp)


def pairs(stamp: Revision) -> pd.DataFrame:
    return query('''SELECT p.store_id,p.product_id,p.template_ordinal,s.store_format,s.format_code,
        x.product_group,x.division,x.department,x.department_group FROM StoreProducts p
        JOIN Stores s USING(store_id) JOIN Products x USING(product_id) ORDER BY p.template_ordinal''',(),stamp)


def observations(stamp: Revision, *, include_test: bool=False) -> pd.DataFrame:
    frame=query('''SELECT s.store_id,s.product_id,s.week_start,s.units,a.in_stock,s.split
        FROM WeeklySales s LEFT JOIN StockAvailability a USING(store_id,product_id,week_start)
        WHERE s.split='historical' OR ?=1 ORDER BY s.store_id,s.product_id,s.week_start''',(int(include_test),),stamp)
    frame['week_start']=pd.to_datetime(frame.week_start)
    return frame


def results(stamp: Revision) -> pd.DataFrame:
    frame=query('''SELECT v.*,s.end_inventory,s.cumulative_holding,s.cumulative_shortage,
        COALESCE(o.quantity,0) AS orders FROM SimulationResults v
        JOIN InventoryStates s ON s.run_id=v.run_id AND s.store_id=v.store_id AND s.product_id=v.product_id AND s.as_of_week=v.week_start
        LEFT JOIN PurchaseOrders o ON o.run_id=v.run_id AND o.store_id=v.store_id AND o.product_id=v.product_id AND o.decision_week=v.week_start''',(),stamp)
    frame['week_start']=pd.to_datetime(frame.week_start)
    return frame


def forecasts(stamp: Revision, run_id: str) -> pd.DataFrame:
    frame=query('''SELECT f.*,s.units AS actual FROM Forecasts f LEFT JOIN WeeklySales s
        ON s.store_id=f.store_id AND s.product_id=f.product_id AND s.week_start=f.target_week
        WHERE f.run_id=? ORDER BY f.forecast_origin,f.store_id,f.product_id,f.horizon,f.quantile''',(run_id,),stamp)
    for col in ['forecast_origin','target_week','fit_cutoff']:
        frame[col]=pd.to_datetime(frame[col])
    return frame


def select(frame: pd.DataFrame, scope: dict, date_col: str | None='week_start') -> pd.DataFrame:
    if frame.empty:return frame.copy()
    selected=frame
    if scope.get('store') is not None:selected=selected.loc[selected.store_id.eq(scope['store'])]
    if scope.get('product') is not None:selected=selected.loc[selected.product_id.eq(scope['product'])]
    if date_col:
        selected=selected.loc[pd.to_datetime(selected[date_col]).between(pd.Timestamp(scope['start']),pd.Timestamp(scope['end']))]
    return selected.copy()


def run(stamp: Revision, run_id: str) -> dict:
    rows=catalog(stamp)
    selected=rows.loc[rows.run_id.eq(run_id)]
    if len(selected)!=1:raise ValueError('Không tìm thấy thực nghiệm.')
    return selected.iloc[0].to_dict()


def score_rows(stamp: Revision, run_id: str, scope: dict) -> pd.DataFrame:
    meta=run(stamp,run_id)
    frame=select(results(stamp),scope)
    return frame.loc[frame.run_id.eq(run_id)&frame.week_start.between(pd.Timestamp(meta['score_start']),pd.Timestamp(meta['score_end']))].copy()


def summarize(frame: pd.DataFrame) -> dict[str,float]:
    """Fill rate is demand weighted; never average per-SKU service percentages."""
    if frame.empty:return {}
    demand=float(frame.demand.sum());holding=float(frame.holding_cost.sum());shortage=float(frame.shortage_cost.sum())
    return {'total_cost':holding+shortage,'holding_cost':holding,'shortage_cost':shortage,
            'fill_rate':float(frame.served.sum())/demand if demand else np.nan,
            'lost_sales':float(frame.lost_sales.sum()),'average_inventory':float(frame.end_inventory.mean())}


def comparison(stamp: Revision, scope: dict) -> pd.DataFrame:
    rows=[]
    for meta in catalog(stamp).to_dict('records'):
        scores=summarize(score_rows(stamp,meta['run_id'],scope))
        if scores:rows.append({**{k:meta[k] for k in ['run_id','experiment_id','model_name','policy_name']},**scores})
    frame=pd.DataFrame(rows)
    if frame.empty:return frame
    benchmark=frame.loc[frame.experiment_id.eq('EXP01'),'total_cost']
    denominator=float(benchmark.iloc[0]) if len(benchmark) else np.nan
    frame['cost_reduction']=1-frame.total_cost/denominator if denominator>0 else np.nan
    return frame


def forecast_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    rows=[]
    point=frame.loc[frame['quantile'].eq(-1)&frame.prediction.notna()&frame.actual.notna()]
    for horizon,g in point.groupby('horizon'):
        error=g.prediction-g.actual;denom=g.actual.sum()
        rows.append({'horizon':int(horizon),'n':len(g),'MAE':error.abs().mean(),'RMSE':np.sqrt((error**2).mean()),
                     'WAPE':error.abs().sum()/denom if denom else np.nan,'Bias':error.mean()})
    return pd.DataFrame(rows)


@st.cache_data(ttl=900,max_entries=16,show_spinner=False)
def segments(stamp: Revision, start: str, end: str) -> pd.DataFrame:
    frame=observations(stamp)
    frame=frame.loc[frame.week_start.between(pd.Timestamp(start),pd.Timestamp(end))]
    if frame.empty:return pd.DataFrame()
    frame=frame.rename(columns={'store_id':'Store','product_id':'Product','week_start':'date','units':'sales'})
    return series_statistics(frame).rename(columns={'Store':'store_id','Product':'product_id'})


@st.cache_data(ttl=900,max_entries=24,show_spinner=False)
def artifact_csv(relative: str, modified_ns: int) -> pd.DataFrame:
    """Explicit internal relative paths only; mtime participates in cache identity."""
    path=(ROOT/relative).resolve()
    path.relative_to(ROOT)
    return pd.read_csv(path)


def csv(relative: str) -> pd.DataFrame:
    path=ROOT/relative
    return artifact_csv(relative,path.stat().st_mtime_ns)


def source_checks(stamp: Revision) -> pd.DataFrame:
    assets=query('SELECT relative_path,sha256 FROM Artifacts',(),stamp)
    rows=[]
    for row in assets.itertuples(index=False):
        path=(ROOT/row.relative_path).resolve();path.relative_to(ROOT)
        actual=sha256(path) if path.is_file() else None
        rows.append({'Tệp':row.relative_path,'SHA-256 đúng':actual==row.sha256})
    return pd.DataFrame(rows)


def model_info(stamp: Revision, run_id: str) -> dict[str,Any]:
    meta=run(stamp,run_id)
    frame=query('SELECT * FROM Models WHERE model_id=?',(meta['primary_model_id'],),stamp)
    result=frame.iloc[0].to_dict();result['config']=json.loads(result.pop('config_json'))
    return result


def explanation_provenance(model_name: str) -> dict[str,str]:
    """Phase6 SHAP/importance came from the last rolling block, not final weights."""
    fits=csv('results/forecasting/fit_log.csv')
    rows=fits.loc[fits.model.eq(model_name)&fits.horizon.eq(1)]
    if rows.empty:return {}
    cutoff=pd.to_datetime(rows.cutoff).max()
    samples=csv(f'results/forecasting/shap_rows_{model_name}_h1.csv')
    return {'fit_cutoff':cutoff.strftime('%Y-%m-%d'),'sample_origin':str(samples.forecast_origin.iloc[0])[:10],
            'version_scope':'rolling_oof','horizon':'H1'}
