"""Read-only redesign acceptance: checksums, SQL metrics and actual HTTP export."""
from __future__ import annotations

import argparse
import hashlib
from io import BytesIO
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from dashboard.services import data, graduation, retail


def sha256(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--http-csv', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    checks: dict = {}
    try:
        baseline = json.loads(args.baseline.read_text('utf-8'))
        if not baseline:
            raise ValueError('Empty preservation baseline')
        changed = [p for p, expected in baseline.items()
                   if not (ROOT/p).is_file() or sha256(ROOT/p) != expected]
        checks['preservation'] = {'files': len(baseline), 'changed': changed}
        if changed:
            raise ValueError('Protected files changed')
        stamp = data.ready()
        first, last = data.date_bounds(stamp)
        scope = {'start': first, 'end': last, 'store': None, 'product': None}
        comparison = graduation.comparison(stamp, scope)
        catalog = data.catalog(stamp)
        if comparison.empty or set(comparison.run_id) != set(catalog.run_id):
            raise ValueError('Missing stored results in the comparison')
        errors = []
        for row in comparison.itertuples():
            meta = data.run(stamp, row.run_id)
            raw = data.query('SELECT prediction,units FROM Forecasts f JOIN WeeklySales s '
                             'ON f.store_id=s.store_id AND f.product_id=s.product_id AND f.target_week=s.week_start '
                             'WHERE f.run_id=? AND quantile=-1 AND target_week BETWEEN ? AND ?',
                             (row.run_id, meta['score_start'], meta['score_end']), stamp)
            diff = raw.prediction.to_numpy() - raw.units.to_numpy()
            cost = data.query('SELECT SUM(holding_cost+shortage_cost) cost, '
                              '1.0*SUM(served)/SUM(demand) fill FROM SimulationResults '
                              'WHERE run_id=? AND week_start BETWEEN ? AND ?',
                              (row.run_id, meta['score_start'], meta['score_end']), stamp).iloc[0]
            expected = [np.abs(diff).mean(), np.sqrt((diff**2).mean()),
                        np.abs(diff).sum()/raw.units.sum(), cost['cost'], cost['fill']]
            actual = [row.MAE, row.RMSE, row.WAPE, row.total_cost, row.fill_rate]
            np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8)
            errors.append({'experiment': row.experiment_id,
                           'max_absolute_difference': float(np.max(np.abs(np.asarray(actual)-expected)))})
        checks['metrics'] = errors
        rid = graduation.run_id(stamp, 'EXP02')
        for h in (1,2,3):
            result = retail.demand_comparison(stamp, rid, scope, h)
            result.to_csv(args.output/f'demand_h{h}.csv', index=False, encoding='utf-8-sig')
            if result.empty or not result.n_pairs.eq(result.expected_pairs).all():
                raise ValueError('Incomplete default demand chart coverage')
        exported = pd.read_csv(BytesIO(args.http_csv.read_bytes()))
        template = data.pairs(stamp)
        np.testing.assert_array_equal(exported[['Store','Product']], template[['store_id','product_id']])
        week = data.query('SELECT MIN(decision_week) week FROM PurchaseOrders WHERE run_id=?', (rid,), stamp).iloc[0].week
        saved = data.query('SELECT store_id,product_id,quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?',
                           (rid, week), stamp)
        matched = exported.merge(saved, left_on=['Store','Product'], right_on=['store_id','product_id'],validate='one_to_one')
        np.testing.assert_array_equal(matched.Orders, matched.quantity)
        if not exported.Orders.ge(0).all() or not np.equal(exported.Orders, np.floor(exported.Orders)).all():
            raise ValueError('Invalid order quantities')
        checks['http_export'] = {'rows': len(exported), 'same_template_order': True, 'same_saved_quantities': True,
                                 'sha256': sha256(args.http_csv)}
        integrity = data.query('PRAGMA quick_check', (), stamp)
        if integrity.iloc[:,0].tolist() != ['ok']:
            raise ValueError('SQLite quick_check failed')
        checks['database'] = {'sha256': sha256(Path(stamp[0])), 'integrity': integrity.to_dict('records')}
        status = 'passed'
    except Exception as error:
        checks['error'] = repr(error)
        status = 'failed'
        raise
    finally:
        (args.output/'verification.json').write_text(json.dumps({'status': status, 'checks': checks},indent=2),encoding='utf-8')
    print('Read-only acceptance:', status, len(comparison), 'configurations;', len(baseline), 'protected files')


if __name__ == '__main__':
    main()
