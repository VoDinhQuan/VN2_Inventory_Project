"""Presentation queries for Graduation Edition; reuse validated V1 data/policy services."""
from __future__ import annotations
import pandas as pd
from . import data

REPRESENTATIVES = {
    'EXP01':'Official Benchmark', 'EXP02':'Moving Average', 'EXP03':'Croston',
    'EXP06S':'LightGBM Mask + Scaling', 'EXP05S':'CatBoost Raw + Scaling',
}


def run_id(stamp: data.Revision, experiment: str) -> str:
    """Find the actual stored run; never invent identifiers when assets are absent."""
    rows=data.catalog(stamp).loc[lambda f:f.experiment_id.eq(experiment)]
    if rows.empty:raise ValueError('Chưa có kết quả cho cấu hình được chọn.')
    return str(rows.iloc[0].run_id)


def comparison(stamp: data.Revision, scope: dict) -> pd.DataFrame:
    """Align accuracy targets and cost to the same official scoring dates and SKU scope."""
    catalog=data.catalog(stamp)
    if catalog.empty:return pd.DataFrame()
    common={**scope,'start':max(str(scope['start']),str(catalog.score_start.max())),
            'end':min(str(scope['end']),str(catalog.score_end.min()))}
    if common['start']>common['end']:return pd.DataFrame()
    costs=data.comparison(stamp,common)
    if costs.empty:return costs
    accuracy=data.official_forecast_metrics_by_run(stamp,common)
    if accuracy.empty:
        for col in ['MAE','RMSE','WAPE']:costs[col]=float('nan')
        return costs
    return costs.merge(accuracy,on='run_id',how='left',validate='one_to_one')


def overview(stamp: data.Revision, scope: dict) -> tuple[pd.DataFrame, dict]:
    """Benchmark is an explicit reference, not a winner selected from test outcomes."""
    rows=data.score_rows(stamp,run_id(stamp,'EXP01'),scope)
    return rows,data.summarize(rows)


def point_metrics(frame: pd.DataFrame) -> dict:
    point=frame.loc[frame['quantile'].eq(-1)&frame.actual.notna()&frame.prediction.notna()]
    if point.empty:return {}
    error=point.prediction-point.actual
    denom=float(point.actual.sum())
    return {'MAE':float(error.abs().mean()),'RMSE':float((error.pow(2).mean())**.5),
            'WAPE':float(error.abs().sum()/denom) if denom else float('nan')}
