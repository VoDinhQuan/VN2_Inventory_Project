"""Phase11 independent, read-only audits; never rewrite frozen experimental artifacts."""
from pathlib import Path
from datetime import datetime
import hashlib
import json
import math
import re
import subprocess
import numpy as np
import pandas as pd
import yaml

from .config import ROOT,KEYS,HISTORY_END
from .data_loader import VN2DataLoader,week_date
from .data_audit import reference_hashes,sha256
from .experiment_tracking import verify_frozen
from .submission import normalize_order


class AuditError(ValueError):
    """A reproducibility or data-contract assertion failed (also enforced under -O)."""


def require(condition: bool, message: str) -> None:
    if not condition:raise AuditError(message)


def completed_run(run: Path | None=None) -> Path:
    """Resolve latest successful run while checking the pointer, not globbing newest folder."""
    if run is not None:
        path=Path(run)
        return (path if path.is_absolute() else ROOT/path).resolve()
    pointer=json.loads((ROOT/'results/official_test/latest.json').read_text(encoding='utf-8'))
    path=ROOT/'results/official_test'/pointer['run_dir']
    require(sha256(path/'manifest.json')==pointer['manifest_sha256'],'Latest pointer manifest mismatch')
    return path


def strict_journal(run: Path, expected_ids: set[str] | None=None, template: pd.DataFrame | None=None) -> dict:
    """Require every experiment/order before each reveal; reject vacuously true empty maps."""
    if expected_ids is None:
        m=json.loads((run/'manifest.json').read_text(encoding='utf-8'))
        expected_ids={e['id'] for e in m['config']['experiments']}
    require(bool(expected_ids),'No expected experiments')
    if template is None:template=VN2DataLoader().read('Week 0 - Submission Template.csv','template')
    index=pd.MultiIndex.from_frame(template[KEYS].astype('int64'))
    events=[json.loads(s) for s in (run/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    require(len(events)==18,'Completed journal must have 8 commit/reveal pairs and 2 completion events')
    previous='0'*64;last_time=None
    for event in events:
        body=dict(event);digest=body.pop('hash',None)
        require(body.get('previous_hash')==previous,'Journal chain broken')
        require(hashlib.sha256(json.dumps(body,sort_keys=True,ensure_ascii=False).encode()).hexdigest()==digest,'Event hash mismatch')
        now=datetime.fromisoformat(body['time'])
        require(now.tzinfo is not None,'Journal time must have timezone')
        require(last_time is None or now>=last_time,'Journal timestamps go backwards')
        last_time=now;previous=digest
    order_count=0
    for week in range(1,9):
        decision,reveal=events[2*(week-1):2*week]
        require((decision.get('event'),decision.get('week'),reveal.get('event'),reveal.get('week'))==
                ('decisions_committed',week,'week_revealed_and_simulated',week),'Commit/reveal ordering mismatch')
        require(reveal.get('date')==week_date(week),'Revealed business week mismatch')
        expected=expected_ids if week<=6 else set()
        require(set(decision.get('order_hashes',{}))==expected,f'Incomplete or unexpected order hashes Week {week}')
        for exp,digest in decision['order_hashes'].items():
            file=run/'orders'/exp/f'Week {week} - {week_date(week)} - Order.csv'
            require(file.is_file() and sha256(file)==digest,f'Submission checksum mismatch: {exp}/{week}')
            frame=pd.read_csv(file)
            require(list(frame.columns[:2])==KEYS and len(frame.columns)==3,'Invalid submission columns')
            normalize_order(frame,index)  # Checks full pairs, sequence, finite integer quantities.
            order_count+=1
    require(events[16].get('event')=='run_completed' and events[16].get('parity_passed') is True,'Parity completion missing')
    require(events[17].get('event')=='all_stages_completed','Run is incomplete or aborted')
    actual=set(p.resolve() for p in (run/'orders').rglob('*.csv'))
    expected_paths={(run/'orders'/exp/f'Week {w} - {week_date(w)} - Order.csv').resolve() for exp in expected_ids for w in range(1,7)}
    require(actual==expected_paths,'Unexpected/missing submission file outside committed six weeks')
    return {'event_count':len(events),'decision_reveal_pairs':8,'submission_files_verified':order_count}


def verify_completed(run: Path | None=None) -> dict:
    """Supplement frozen v1 verification with selection/test/evidence checks omitted in v1."""
    run=completed_run(run);m=verify_frozen(run)
    for group in [m['selection_evidence'],m['preflight']['source_hashes']]:
        require(all(sha256(ROOT/k)==v for k,v in group.items()),'Selection evidence or preflight source changed')
    require(sha256(run/'preflight_tests.xml')==m['preflight']['test_xml_sha256'],'Preflight XML changed')
    handover=ROOT/'reports/final_experiments'/run.name/'artifact_checksums.json'
    require(handover.is_file(),'Required final handover checksum file absent')
    count=0
    for rel,digest in json.loads(handover.read_text(encoding='utf-8')).items():
        file=ROOT/rel
        if file.is_relative_to(run):
            require(sha256(file)==digest,f'Frozen result changed: {rel}');count+=1
    return {'status':'passed','run_id':run.name,'manifest_sha256':sha256(run/'manifest.json'),
            'result_artifacts_verified':count,**strict_journal(run)}


def validate_frozen_training_config(config: dict) -> None:
    """Frozen v1 runner hardcodes these knobs: reject mismatches in safe reproduction."""
    expected={'seed':2026,'threads':2,'max_trees':80,'early_stopping_rounds':10,
              'training_origin_step':4,'first_training_origin_index':52,'oof_origin_indices':[116,153]}
    for key,value in expected.items():require(config.get(key)==value,f'Frozen v1 does not implement noncanonical {key}; create a versioned research protocol')


def compare_observations(connection, expected: pd.DataFrame) -> None:
    """Compare values and keys; equal row counts/FK integrity alone are insufficient."""
    actual=pd.read_sql_query('''SELECT s.store_id,s.product_id,s.week_start,s.units,a.in_stock
        FROM WeeklySales s JOIN StockAvailability a USING(store_id,product_id,week_start)''',connection)
    keys=['store_id','product_id','week_start'];cols=keys+['units','in_stock']
    left=actual[cols].copy();right=expected[cols].copy()
    for f in [left,right]:
        f['week_start']=pd.to_datetime(f.week_start).dt.strftime('%Y-%m-%d')
        for col in ['units','in_stock']:f[col]=pd.to_numeric(f[col]).astype('Float64')
    try:pd.testing.assert_frame_equal(left.sort_values(keys).reset_index(drop=True),right.sort_values(keys).reset_index(drop=True),check_dtype=False)
    except AssertionError as error:raise AuditError('Database observation keys/values differ from source') from error


def research_audit() -> dict:
    """Recompute metrics, actual-label joins and training eligibility without using training code."""
    from .eda import load_verified_history
    from .model_registry import load_bundle
    history,_=load_verified_history();wide=history.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
    flags=history.pivot(index=KEYS,columns='date',values='in_stock').reindex(wide.index)
    dates=list(wide.columns);values=wide.to_numpy(dtype=float);in_stock=flags.to_numpy(dtype=bool)
    config=yaml.safe_load((ROOT/'configs/models/experiment.yaml').read_text());validate_frozen_training_config(config)
    selected=json.loads((ROOT/'results/forecasting/selected_params.json').read_text())
    max_diff=0.;metrics_checked=0;prediction_counts={};training_bundles=0
    for folder in ['baselines','forecasting']:
        directory=ROOT/'results'/folder;pred=pd.read_parquet(directory/'oof_predictions.parquet')
        prediction_counts[folder]=len(pred)
        require(not pred.duplicated(['model',*KEYS,'forecast_origin','horizon']).any(),'Duplicate OOF keys')
        require(pred.groupby(['model','forecast_origin','horizon']).size().eq(len(wide)).all(),'Dropped SKU in OOF')
        require((pred.target_week-pred.forecast_origin).dt.days.eq(pred.horizon*7).all(),'OOF horizon misalignment')
        cutoff=pred.training_cutoff if folder=='baselines' else pd.to_datetime(pred.fit_cutoff)
        require(cutoff.le(pred.forecast_origin).all() and pred.target_week.max()<=pd.Timestamp(HISTORY_END),'OOF temporal violation')
        require(np.isfinite(pred.prediction).all() and pred.prediction.ge(0).all(),'Invalid OOF prediction')
        joined=pred.merge(history[KEYS+['date','sales']],left_on=KEYS+['target_week'],right_on=KEYS+['date'],validate='many_to_one')
        require(joined.actual.eq(joined.sales).all(),'OOF labels do not match dataset')
        point=pred if folder=='baselines' else pred.loc[pred['quantile'].isna()]
        declared=pd.read_csv(directory/'metrics_horizon.csv')
        for (model,h),g in point.groupby(['model','horizon']):
            e=g.prediction.to_numpy()-g.actual.to_numpy();denom=np.abs(g.actual.to_numpy()).sum()
            numbers={'MAE':np.abs(e).mean(),'RMSE':math.sqrt(np.mean(e*e)),
                     'WAPE':np.abs(e).sum()/denom if denom else np.nan,'Bias':e.mean()}
            row=declared.loc[declared.model.eq(model)&declared.horizon.eq(h)]
            require(len(row)==1,'Missing metric group')
            for name,value in numbers.items():
                delta=abs(float(row.iloc[0][name])-value);max_diff=max(max_diff,delta);metrics_checked+=1
                require(delta<1e-9,'OOF metric mismatch')
        if folder=='baselines':
            for origin,g in pred.groupby('forecast_origin'):
                train=values[:,:dates.index(origin)+1];scales=np.abs(np.diff(train,axis=1)).mean(axis=1)
                expected=pd.Series(scales,index=wide.index)
                observed=g.set_index(KEYS).mase_scale
                require(np.allclose(observed.to_numpy(),expected.reindex(observed.index).to_numpy(),atol=1e-12,rtol=0),'MASE denominator uses wrong period')
    for path in (ROOT/'models/phase6').glob('*.joblib'):
        bundle=load_bundle(path);h=int(path.name.split('_h')[1].split('_')[0]);end=dates.index(pd.Timestamp(bundle['cutoff']))
        origins=[i for i in range(52,157,4) if i+h<=end]
        mask='_mask_' in path.name
        eligible=np.ones((len(wide),len(origins)),dtype=bool)
        for j,origin in enumerate(origins):
            eligible[:,j]=np.isfinite(values[:,origin+h]) & (in_stock[:,origin+h] if mask else True)
        require(bundle['training_rows']==int(eligible.sum()),f'Training label count/cutoff mismatch: {path.name}')
        require(bundle['params']==selected[bundle['family']],'Bundle HPO parameters do not match selected values')
        require(not {'target_observed','target_proxy','target_scaled','sample_weight','actual','prediction'} & set(bundle['schema'].columns),'Target entered model features')
        training_bundles+=1
    trials={}
    for family in ['lightgbm','catboost']:
        table=pd.read_csv(ROOT/f'results/forecasting/optuna_{family}.csv')
        require(len(table)==config['trials_per_family'] and table.state.eq('COMPLETE').all(),'Optuna trial completion differs from protocol')
        trials[family]=len(table)
    return {'status':'passed','oof_rows':prediction_counts,'all_599_pairs_each_origin_horizon':True,
            'metrics_recomputed':metrics_checked,'max_metric_difference':max_diff,'training_bundles_checked':training_bundles,
            'mase_origin_denominators_valid':True,'completed_trials':trials,
            'scope':'Historical only; no proposed-policy Official Test decisions executed'}


def fixed_order_parity(run: Path | None=None) -> dict:
    """Re-score immutable saved orders only; never invoke a forecasting policy or select parameters."""
    from .official_adapter import OfficialAdapter
    run=completed_run(run);verify_completed(run)
    rows=[]
    with OfficialAdapter(allow_official_test=True) as adapter:
        for directory in sorted((run/'orders').iterdir()):
            raw=adapter.simulator.read_orders(directory)
            orders=[adapter.simulator.check_order(f,adapter.data['template'].index) for f in raw]
            summary,_,_=adapter.compare(orders)
            require(summary['passed'],f'Official parity failed {directory.name}')
            rows.append({'experiment':directory.name,**summary})
    return {'status':'passed','kind':'fixed_order_parity_replay_not_new_official_experiment','experiments':rows}


def security_scan() -> dict:
    """Redacted local source scan; dependency compatibility != CVE certification."""
    tracked=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard','-z'],cwd=ROOT).decode().split('\0')
    patterns=[r'AKIA[0-9A-Z]{16}',r'sk-[A-Za-z0-9]{24,}',r'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----']
    hits=[];files=0
    for relative in tracked:
        path=ROOT/relative
        if path.suffix not in {'.py','.md','.toml','.yaml','.yml','.json','.txt','.ipynb'} or not path.is_file():continue
        text=path.read_text(encoding='utf-8',errors='replace');files+=1
        for i,line in enumerate(text.splitlines(),1):
            if any(re.search(pattern,line) for pattern in patterns):hits.append({'path':relative,'line':i,'value':'[REDACTED]'})
    return {'status':'passed' if not hits else 'review_required','files_scanned':files,'potential_secrets':hits,
            'limitations':'Pattern scan only, no guarantee of no secrets; pip check separately, no CVE/penetration certification.'}


def database_metrics(connection) -> dict:
    """Compare all stored metric values to their declared source rows, including MASE/q."""
    cache={};checked=0
    rows=connection.execute('''SELECT e.*,r.experiment_id,a.relative_path FROM ExperimentMetrics e
        JOIN SimulationRuns r USING(run_id) JOIN Artifacts a ON a.artifact_id=e.source_artifact_id''').fetchall()
    for row in rows:
        relative=row['relative_path']
        if relative not in cache:cache[relative]=pd.read_csv(ROOT/relative)
        source=cache[relative];name=row['metric_name']
        if relative.endswith('/comparison.csv'):
            match=source.loc[source.experiment.eq(row['experiment_id'])]
        elif relative.endswith('/quantile_metrics.csv'):
            match=source.loc[source.horizon.eq(row['horizon'])&source['quantile'].eq(row['quantile'])]
        else:
            match=source.loc[source.model.eq(row['experiment_id'])]
            if 'horizon' in source:match=match.loc[match.horizon.eq(row['horizon'])]
        require(len(match)==1 and name in match,'Metric provenance row missing/ambiguous')
        expected=match.iloc[0][name];actual=row['value']
        if pd.isna(expected):require(actual is None,'Undefined metric must be NULL')
        else:require(actual is not None and abs(float(actual)-float(expected))<1e-12,'Stored metric differs from source CSV')
        checked+=1
    return {'status':'passed','metric_rows_checked':checked}
