"""Read-only graduation acceptance: reuse frozen artifacts, never train or place new orders."""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import json
from pathlib import Path
import sys
import time
import traceback

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
REPRESENTATIVES = {
    'EXP01': 'official', 'EXP02': 'ma_26', 'EXP03': 'croston',
    'EXP06S': 'lightgbm_mask_scale1', 'EXP05S': 'catboost_raw_scale1',
}
ALLOWED_UPDATES = {'README.md', 'PROJECT_STATUS.md', 'CHANGELOG.md',
                   'docs/ML_GRADUATION_SCOPE.md', 'docs/FINAL_CHECKLIST.md'}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        while chunk := handle.read(8*1024*1024):
            digest.update(chunk)
    return digest.hexdigest()


def preserve_baseline(baseline: dict[str, str]) -> dict:
    """Check every pre-existing protected file, including the complete UI and old evidence."""
    changed = [p for p, expected in baseline.items()
               if p not in ALLOWED_UPDATES and (not (ROOT/p).is_file() or sha256(ROOT/p) != expected)]
    if changed:
        raise ValueError('Protected files changed: ' + repr(changed))
    website = [p for p in baseline if p.startswith(('dashboard/', '.streamlit/')) or p == 'run_dashboard.bat']
    return {'baseline_files': len(baseline), 'protected_files': sum(p not in ALLOWED_UPDATES for p in baseline),
            'website_files_unchanged': len(website), 'changed_protected': []}


def calculate_metrics(prediction: np.ndarray, actual: np.ndarray) -> dict[str, float]:
    """Independent reference calculation for evidence, not a production metric replacement."""
    p, y = np.asarray(prediction, dtype=float), np.asarray(actual, dtype=float)
    if p.shape != y.shape or not p.size or not np.isfinite(p).all() or not np.isfinite(y).all():
        raise ValueError('Expected nonempty aligned finite prediction/actual arrays')
    error = p-y
    return {'MAE': float(np.abs(error).mean()), 'RMSE': float(np.sqrt(np.mean(error**2))),
            'WAPE': float(np.abs(error).sum()/np.abs(y).sum()) if np.abs(y).sum() else float('nan'),
            'Bias': float(error.mean())}


def with_initial_snapshot(states: pd.DataFrame, pipeline: pd.DataFrame,
                          initial: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Week zero comes from RawInitialStates; generated state/pipeline start at week one."""
    keys = ['store_id', 'product_id', 'forecast_origin']
    state_rows = pd.concat([initial[keys+['on_hand']], states], ignore_index=True)
    pending_rows = pd.concat([initial[keys+['pipeline']], pipeline], ignore_index=True)
    if state_rows.duplicated(keys).any() or pending_rows.duplicated(keys).any():
        raise ValueError('Ambiguous duplicate initial/generated inventory snapshot')
    return state_rows, pending_rows


def source_inventory(output: Path) -> dict:
    """Static dependency inventory; dynamic imports/runpy are explicitly not a dead-code proof."""
    records = []
    for folder in ['src', 'scripts', 'dashboard', 'tests']:
        for path in sorted((ROOT/folder).rglob('*.py')):
            if '__pycache__' in path.parts:
                continue
            tree = ast.parse(path.read_text('utf-8-sig'), filename=str(path))
            imports: list[str] = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imports.extend(n.name for n in node.names)
                elif isinstance(node, ast.ImportFrom):
                    imports.append('.'*node.level+(node.module or '')+':'+','.join(n.name for n in node.names))
            records.append({'file': path.relative_to(ROOT).as_posix(), 'sha256': sha256(path),
                            'functions': sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree)),
                            'classes': sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree)),
                            'imports': '; '.join(sorted(set(imports))), 'docstring': ast.get_docstring(tree) or ''})
    pd.DataFrame(records).to_csv(output/'module_inventory.csv', index=False, encoding='utf-8-sig')
    imported = []
    candidates = list((ROOT/'src').rglob('*.py'))
    for directory in ['dashboard/services', 'dashboard/components', 'dashboard/styles', 'dashboard/utils']:
        candidates.extend((ROOT/directory).glob('*.py'))
    for path in sorted(candidates):
        if '__pycache__' in path.parts:
            continue
        module = '.'.join(path.relative_to(ROOT).with_suffix('').parts)
        importlib.import_module(module)
        imported.append(module)
    return {'python_files_parsed': len(records), 'safe_modules_imported': imported,
            'note': 'App/page scripts are executed by AppTest/HTTP/Chrome, not imported as libraries. Dynamic runpy/serialization means static unused does not imply removable.'}


def old_thesis_bindings() -> dict:
    from scripts.verify_thesis import verify_table
    base = ROOT/'reports/thesis'
    tables = json.loads((base/'table_manifest.json').read_text('utf-8'))
    for key, item in tables.items():
        verify_table(key, item)
    bindings = json.loads((base/'render_bindings.json').read_text('utf-8'))
    for binding in bindings:
        if binding['rendered'] not in (ROOT/binding['file']).read_text('utf-8'):
            raise ValueError('Old thesis binding broken: '+binding['key'])
    for path, digest in json.loads((base/'artifact_hashes.json').read_text('utf-8')).items():
        if sha256(ROOT/path) != digest:
            raise ValueError('Old thesis source changed: '+path)
    return {'original_tables_reconstructed': len(tables), 'original_bindings_preserved': len(bindings)}


def build_tables(output: Path) -> dict:
    """Export real scoped comparison tables and independent Order-up-to arithmetic."""
    from dashboard.services import data, graduation
    stamp = data.ready()
    run_dir = data.official_run_dir()
    if not run_dir:
        raise ValueError('Missing pointer to a completed official run')
    directory = ROOT/'results/official_test'/run_dir
    tables = output/'tables'
    tables.mkdir()
    comparison = pd.read_csv(directory/'comparison.csv')
    wanted = comparison.set_index('experiment').loc[list(REPRESENTATIVES)].reset_index()
    wanted.to_csv(tables/'official_pooled.csv', index=False)
    weekly = pd.read_csv(directory/'weekly_costs.csv')
    weekly.loc[weekly.experiment.isin(REPRESENTATIVES)].to_csv(tables/'weekly_costs.csv', index=False)
    historical = pd.read_csv(ROOT/'results/forecasting/metrics_overall.csv')
    historical.loc[historical.model.isin(list(REPRESENTATIVES.values())[1:])].to_csv(tables/'historical_pooled.csv', index=False)
    horizons = pd.read_csv(ROOT/'results/forecasting/metrics_horizon.csv')
    horizons.loc[horizons.model.isin(list(REPRESENTATIVES.values())[1:])].to_csv(tables/'historical_horizons.csv', index=False)
    scope = {'start': data.date_bounds(stamp)[0], 'end': data.date_bounds(stamp)[1],
             'store': None, 'product': None, 'pair_keys': None}
    dashboard = graduation.comparison(stamp, scope)
    dashboard.loc[dashboard.experiment_id.isin(REPRESENTATIVES)].to_csv(tables/'dashboard_score_window.csv', index=False)
    checks, trace_rows = [], 0
    for experiment, model in REPRESENTATIVES.items():
        rid = graduation.run_id(stamp, experiment)
        meta = data.run(stamp, rid)
        raw = data.query('SELECT f.store_id,f.product_id,f.forecast_origin,f.horizon,f.target_week,f.prediction,s.units AS actual '
                         'FROM Forecasts f JOIN WeeklySales s ON s.store_id=f.store_id AND s.product_id=f.product_id '
                         'AND s.week_start=f.target_week WHERE f.run_id=? AND f.quantile=-1', (rid,), stamp)
        expected = calculate_metrics(raw.prediction.to_numpy(), raw.actual.to_numpy())
        declared = wanted.loc[wanted.experiment.eq(experiment)].iloc[0]
        for key, value in expected.items():
            np.testing.assert_allclose(value, declared[key], atol=1e-9, rtol=0)
        scoring = raw.loc[raw.target_week.between(meta['score_start'], meta['score_end'])]
        score_metrics = calculate_metrics(scoring.prediction.to_numpy(), scoring.actual.to_numpy())
        shown = dashboard.loc[dashboard.run_id.eq(rid)].iloc[0]
        for key in ['MAE', 'RMSE', 'WAPE']:
            np.testing.assert_allclose(score_metrics[key], shown[key], atol=1e-9, rtol=0)
        checks.append({'experiment': experiment, 'pooled_forecast_rows': len(raw), 'score_window_rows': len(scoring),
                       'pooled_metrics': expected, 'score_window_metrics': score_metrics})
        if experiment == 'EXP01':
            continue
        target = raw.groupby(['store_id', 'product_id', 'forecast_origin']).agg(target=('prediction', 'sum'), horizons=('horizon', 'nunique')).reset_index()
        assert target.horizons.eq(3).all()
        states = data.query('SELECT store_id,product_id,as_of_week AS forecast_origin,end_inventory AS on_hand FROM InventoryStates WHERE run_id=?', (rid,), stamp)
        pipeline = data.query('SELECT store_id,product_id,as_of_week AS forecast_origin,SUM(quantity) AS pipeline FROM InventoryPipeline WHERE run_id=? GROUP BY store_id,product_id,as_of_week', (rid,), stamp)
        initial = data.query('SELECT store_id,product_id,as_of_week AS forecast_origin,end_inventory AS on_hand,transit_w1+transit_w2 AS pipeline FROM RawInitialStates', (), stamp)
        states, pipeline = with_initial_snapshot(states, pipeline, initial)
        orders = data.query('SELECT store_id,product_id,decision_week,quantity FROM PurchaseOrders WHERE run_id=?', (rid,), stamp)
        orders['forecast_origin'] = (pd.to_datetime(orders.decision_week)-pd.Timedelta(weeks=1)).dt.strftime('%Y-%m-%d')
        keys = ['store_id', 'product_id', 'forecast_origin']
        joined = orders.merge(target, on=keys, validate='one_to_one').merge(states, on=keys, validate='one_to_one').merge(pipeline, on=keys, how='left', validate='one_to_one')
        assert len(joined) == len(orders)
        expected_orders = np.ceil(np.maximum(joined.target-joined.on_hand-joined.pipeline.fillna(0), 0)).astype('int64')
        np.testing.assert_array_equal(joined.quantity, expected_orders)
        trace_rows += len(joined)
    ablation = comparison.loc[comparison.experiment.isin(['EXP06', 'EXP06S', 'EXP05', 'EXP05S'])]
    ablation.to_csv(tables/'scaling_ablation.csv', index=False)
    return {'source_run': directory.name, 'scopes': checks, 'order_up_to_decisions_recomputed': trace_rows,
            'official_inventory_scope': 'weeks3-8', 'forecast_pooled_scope': '6 origins x H1-H3',
            'dashboard_scope': 'target_week in score weeks3-8',
            'sources': {p.relative_to(ROOT).as_posix(): sha256(p) for p in [directory/'comparison.csv', directory/'weekly_costs.csv', ROOT/'results/forecasting/metrics_overall.csv', ROOT/'results/forecasting/metrics_horizon.csv']}}


def saved_model_inference(baseline: dict[str, str], output: Path) -> dict:
    from dashboard.services import data, graduation
    from src.eda import load_verified_history
    from scripts.run_official_test import FrozenForecaster
    from src.config import KEYS
    # Only trusted local bundles with the preserved SHA are eligible for deserialization.
    paths = list((ROOT/'models/phase6').glob('*.joblib'))
    for path in paths:
        if sha256(path) != baseline[path.relative_to(ROOT).as_posix()]:
            raise ValueError('Untrusted/modified model bundle: '+str(path))
    history, _ = load_verified_history()
    stamp = data.ready()
    pairs = data.pairs(stamp)
    index = pd.MultiIndex.from_arrays([pairs.store_id, pairs.product_id], names=KEYS)
    forecaster = FrozenForecaster(index)
    records: list[dict] = []
    maximum = 0.
    for experiment in ['EXP06S', 'EXP05S']:
        variant = REPRESENTATIVES[experiment]
        actual = forecaster.ml(history, variant)
        stored = data.query('SELECT store_id,product_id,horizon,prediction FROM Forecasts '
                            'WHERE run_id=? AND forecast_origin=? AND quantile=-1',
                            (graduation.run_id(stamp, experiment), str(history.date.max().date())), stamp)
        for h in [1, 2, 3]:
            target = stored.loc[stored.horizon.eq(h)].set_index(['store_id', 'product_id']).reindex(pd.MultiIndex.from_arrays([pairs.store_id, pairs.product_id]))
            np.testing.assert_allclose(actual[:, h-1], target.prediction, atol=1e-8, rtol=0)
            delta = np.abs(actual[:, h-1]-target.prediction.to_numpy())
            maximum = max(maximum, float(delta.max()))
            records.extend({'experiment': experiment, 'store_id': int(s), 'product_id': int(p), 'horizon': h,
                            'stored_prediction': float(y), 'reproduced_prediction': float(yhat), 'absolute_difference': float(d)}
                           for s,p,y,yhat,d in zip(pairs.store_id,pairs.product_id,target.prediction,actual[:,h-1],delta))
    pd.DataFrame(records).to_csv(output/'inference_reproduction.csv', index=False)
    return {'inference_rows': len(records), 'final_bundles_used': len(forecaster.bundles),
            'max_absolute_difference': maximum, 'history_end': str(history.date.max().date()),
            'scope': 'Reproduce already stored week-zero point forecasts; no fit, new policy choice or Official decision.'}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    baseline = json.loads(args.baseline.read_text('utf-8'))
    checks = []
    def check(name, callback):
        started = time.perf_counter()
        try:
            detail = callback()
            checks.append({'name': name, 'status': 'passed', 'details': detail, 'seconds': time.perf_counter()-started})
        except Exception as error:
            checks.append({'name': name, 'status': 'failed', 'error': str(error), 'traceback': traceback.format_exc(), 'seconds': time.perf_counter()-started})
        print(name, checks[-1]['status'], flush=True)
    check('baseline_and_website', lambda: preserve_baseline(baseline))
    check('source_imports_and_inventory', lambda: source_inventory(args.output))
    from src import qa
    check('frozen_manifest_and_sequential_journal', qa.verify_completed)
    check('historical_oof_and_all_model_metadata', qa.research_audit)
    check('same_saved_orders_official_parity', qa.fixed_order_parity)
    def database():
        from scripts.verify_database import verify
        return verify(output=args.output/'database')
    check('database_and_artifact_integrity', database)
    check('original_thesis_evidence', old_thesis_bindings)
    check('metrics_scopes_and_order_formula', lambda: build_tables(args.output))
    check('saved_final_model_inference', lambda: saved_model_inference(baseline, args.output))
    check('baseline_after_checks', lambda: preserve_baseline(baseline))
    result = {'status': 'passed' if all(c['status']=='passed' for c in checks) else 'failed', 'checks': checks,
              'training_performed': False, 'new_official_orders': False,
              'limitations': ['Static imports are not full dynamic reachability proof',
                              'Stored-order rescoring and initial-origin inference are diagnostics, not a new independent scientific test',
                              'University format and student rehearsal remain unverified']}
    with (args.output/'verification.json').open('x', encoding='utf-8') as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2, default=str)
    if result['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
