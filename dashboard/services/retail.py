"""Read-only presentation aggregates; no training, model selection or simulation."""
from __future__ import annotations

import pandas as pd
from dashboard.services import data


def demand_comparison(stamp: data.Revision, run_id: str, scope: dict,
                      horizon: int = 3) -> pd.DataFrame:
    """One stored horizon per target/SKU, clipped to the run's scoring window.

    Actual is observed VN2 sales used as simulation demand. Missing pairs are
    counted in coverage, never filled with zero. Fixing a horizon prevents
    counting one realized target three times across overlapping origins.
    """
    if horizon not in (1, 2, 3):
        raise ValueError('Horizon phải là 1, 2 hoặc 3.')
    meta = data.run(stamp, run_id)
    clauses = ['f.run_id=?', 'f.quantile=-1', 'f.horizon=?', 'f.target_week BETWEEN ? AND ?']
    params: list = [run_id, horizon, max(scope['start'], meta['score_start']),
                    min(scope['end'], meta['score_end'])]
    for key, col in [('store', 'store_id'), ('product', 'product_id')]:
        if scope.get(key) is not None:
            clauses.append(f'f.{col}=?')
            params.append(int(scope[key]))
    raw = data.query(
        'SELECT f.store_id,f.product_id,f.target_week,f.prediction,s.units AS actual '
        'FROM Forecasts f LEFT JOIN WeeklySales s ON s.store_id=f.store_id '
        'AND s.product_id=f.product_id AND s.week_start=f.target_week WHERE '
        + ' AND '.join(clauses), tuple(params), stamp)
    columns = ['week_start', 'actual', 'prediction', 'n_pairs', 'expected_pairs']
    if raw.empty:
        return pd.DataFrame(columns=columns)
    if raw.duplicated(['store_id', 'product_id', 'target_week']).any():
        raise ValueError('Có nhiều dự báo cho cùng SKU, horizon và tuần đích.')
    raw = raw.loc[raw.actual.notna() & raw.prediction.notna()].copy()
    if raw.empty:
        return pd.DataFrame(columns=columns)
    result = raw.groupby('target_week', as_index=False).agg(
        actual=('actual', 'sum'), prediction=('prediction', 'sum'), n_pairs=('store_id', 'size'))
    result = result.rename(columns={'target_week': 'week_start'})
    result['week_start'] = pd.to_datetime(result.week_start)
    result['expected_pairs'] = len(data.scoped_pairs(stamp, scope))
    return result[columns]
