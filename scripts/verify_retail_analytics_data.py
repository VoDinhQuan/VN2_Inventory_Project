"""Reconcile UI aggregates and exported orders against raw SQLite and frozen hashes."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dashboard.services import data, graduation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--csv', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    baseline = json.loads(args.baseline.read_text('utf-8'))
    directories = {path.split('/')[0] for path in baseline if not path.startswith('reports/')}
    directories.add('reports/graduation_ui')
    current = {
        path.relative_to(ROOT).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for directory in directories for path in (ROOT/directory).rglob('*')
        if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc'
    }
    assert current == baseline, 'Frozen inventory or content changed'
    stamp = data.ready()
    start, end = data.date_bounds(stamp)
    scope = {'start': start, 'end': end, 'store': None, 'product': None, 'pair_keys': None}
    rows = graduation.comparison(stamp, scope)
    differences = []
    for row in rows.itertuples():
        meta = data.run(stamp, row.run_id)
        params = (row.run_id, meta['score_start'], meta['score_end'])
        scores = data.query('SELECT SUM(holding_cost+shortage_cost) AS cost, '
                            '1.0*SUM(served)/SUM(demand) AS fill FROM SimulationResults '
                            'WHERE run_id=? AND week_start BETWEEN ? AND ?', params, stamp).iloc[0]
        raw = data.query('SELECT f.prediction, s.units AS actual FROM Forecasts f '
                         'JOIN WeeklySales s ON s.store_id=f.store_id AND s.product_id=f.product_id '
                         'AND s.week_start=f.target_week WHERE f.run_id=? AND f.quantile=-1 '
                         'AND f.target_week BETWEEN ? AND ?', params, stamp)
        errors = raw.prediction.to_numpy()-raw.actual.to_numpy()
        expected = [np.abs(errors).mean(), np.sqrt(np.mean(errors**2)),
                    np.abs(errors).sum()/raw.actual.sum() if raw.actual.sum() else np.nan]
        np.testing.assert_allclose([row.MAE, row.RMSE, row.WAPE], expected, atol=1e-9, rtol=0, equal_nan=True)
        np.testing.assert_allclose([row.total_cost, row.fill_rate], [scores['cost'], scores['fill']], atol=1e-9, rtol=0, equal_nan=True)
        differences.append({'experiment': row.experiment_id,
                            'metric_max_difference': float(np.nanmax(np.abs(np.array(expected)-[row.MAE, row.RMSE, row.WAPE]))),
                            'cost_difference': abs(float(row.total_cost-scores['cost'])),
                            'fill_difference': abs(float(row.fill_rate-scores['fill']))})
    exported = pd.read_csv(args.csv)
    rid = graduation.run_id(stamp, 'EXP02')
    week = data.query('SELECT MIN(decision_week) AS week FROM PurchaseOrders WHERE run_id=?', (rid,), stamp).iloc[0].week
    orders = data.query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?', (rid, week), stamp)
    pairs = data.pairs(stamp)
    np.testing.assert_array_equal(exported[['Store', 'Product']].to_numpy(), pairs[['store_id', 'product_id']].to_numpy())
    matched = exported.merge(orders, left_on=['Store', 'Product'], right_on=['store_id', 'product_id'], validate='one_to_one')
    np.testing.assert_array_equal(matched.Orders, matched.quantity)
    result = {'status': 'PASS', 'frozen_files': len(baseline), 'changed': [],
              'comparison': differences, 'csv_rows': len(exported), 'quantity_mismatches': 0,
              'template_order_matches': True, 'csv_source_decision_week': week,
              'database_sha256': current['database/vn2.sqlite3']}
    with args.output.open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
    print('Verified', len(baseline), 'frozen files,', len(rows), 'configurations,', len(exported), 'CSV rows')


if __name__ == '__main__':
    main()
