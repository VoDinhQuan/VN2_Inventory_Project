"""Atomic, immutable import of real VN2 observations and completed experiment artifacts.

This is a post-experiment projection, never a training/model-selection service.
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import logging
import sqlite3
import yaml

import numpy as np
import pandas as pd

from ..config import ROOT, HISTORY_END, KEYS
from ..database import connect, initialize, transaction
from ..data_loader import VN2DataLoader, to_long
from ..data_audit import reference_hashes, sha256
from ..eda import load_verified_history
from ..experiment_tracking import verify_frozen
from ..model_registry import load_bundle

LOGGER = logging.getLogger(__name__)
TABLES = {'ImportBatches','Artifacts','Weeks','Stores','Products','StoreProducts','WeeklySales',
          'StockAvailability','RawInitialStates','Models','ModelArtifacts','InventoryPolicies',
          'SimulationRuns','RunModels','RunArtifacts','Forecasts','InventoryStates','InventoryPipeline',
          'PurchaseOrders','SimulationResults','ExperimentMetrics'}


def insert_frame(connection: sqlite3.Connection, table: str, frame: pd.DataFrame) -> None:
    """Bind every value; only schema-whitelisted identifiers may enter SQL text."""
    if table not in TABLES:
        raise ValueError('Unknown import table')
    fields={r[1] for r in connection.execute(f'PRAGMA table_info("{table}")')}
    if not len(frame.columns) or not set(frame.columns).issubset(fields):
        raise ValueError('Unknown import columns')
    data=frame.copy()
    for col in data:
        if pd.api.types.is_datetime64_any_dtype(data[col]):
            data[col]=data[col].dt.strftime('%Y-%m-%d')
    data=data.astype(object).where(data.notna(),None)
    columns=','.join(f'"{c}"' for c in data.columns)
    connection.executemany(f'INSERT INTO "{table}" ({columns}) VALUES ({",".join("?" for _ in data.columns)})',
                           data.itertuples(index=False,name=None))


def _json(value: object) -> str:
    return json.dumps(value,ensure_ascii=False,sort_keys=True,allow_nan=False,default=str)


def _date(value: object) -> str:
    return pd.Timestamp(value).strftime('%Y-%m-%d')


def _frame(connection: sqlite3.Connection, table: str, **values: object) -> None:
    insert_frame(connection,table,pd.DataFrame([values]))


def _journal(run: Path) -> dict[int,dict]:
    """Verify commit-before-reveal records and all submission checksums."""
    events=[json.loads(s) for s in (run/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    previous='0'*64
    for e in events:
        body=dict(e); digest=body.pop('hash')
        if body['previous_hash']!=previous or hashlib.sha256(_json_chain(body).encode()).hexdigest()!=digest:
            raise ValueError('Invalid decision journal hash chain')
        previous=digest
    decisions={}
    for week in range(1,9):
        d,r=events[2*(week-1):2*week]
        if (d['event'],d['week'],r['event'],r['week'])!=('decisions_committed',week,'week_revealed_and_simulated',week):
            raise ValueError('Decision/reveal sequence changed')
        if d['time']>r['time']:
            raise ValueError('Decision timestamp after reveal')
        for exp,digest in d['order_hashes'].items():
            files=list((run/'orders'/exp).glob(f'Week {week} - *.csv'))
            if len(files)!=1 or sha256(files[0])!=digest:
                raise ValueError('Submission checksum changed')
        decisions[week]=d
    if events[-1]['event']!='all_stages_completed':
        raise ValueError('Only completed runs can be imported, never aborted experiments')
    return decisions


def _json_chain(value: dict) -> str:
    # Must match original experiment_tracking encoding, including default whitespace.
    return json.dumps(value,sort_keys=True,ensure_ascii=False)


def import_project(db_path: Path | str | None = None, *, run_dir: Path | None = None,
                   include_validation: bool = False) -> dict:
    """Import a frozen completed run and optionally Phase5/6 OOF, atomically and idempotently.

    A database is an immutable projection of one input fingerprint in Phase9. A different
    snapshot/options requires a new DB, rather than overwriting existing observations.
    """
    if run_dir is None:
        latest=json.loads((ROOT/'results/official_test/latest.json').read_text())
        run_dir=ROOT/'results/official_test'/latest['run_dir']
    run=Path(run_dir)
    if not run.is_absolute():
        run=ROOT/run
    run=run.resolve()
    run.relative_to(ROOT)  # Portable provenance only for project-local trusted artifacts.
    manifest=verify_frozen(run)
    decisions=_journal(run)
    before=reference_hashes()
    loader=VN2DataLoader()
    history,_=load_verified_history()
    historical=loader.load_history()
    pd.testing.assert_frame_equal(history,historical.long,check_dtype=False)
    observed_test=loader.load_official_test(allow_official_test=True).rename(columns={'simulation_input_demand':'sales'})
    flags_path=loader.config.data_dir/'Week 0 - In Stock.csv'
    flags=to_long(loader.read(flags_path.name,'in_stock'),'in_stock')
    observed_test=observed_test.merge(flags,on=KEYS+['date'],validate='one_to_one')
    observations=pd.concat([history[['Store','Product','date','sales','in_stock','split']],observed_test],ignore_index=True)
    revealed=pd.read_parquet(run/'revealed_actuals.parquet').sort_values(KEYS+['date']).reset_index(drop=True)
    pd.testing.assert_frame_equal(observed_test[revealed.columns].sort_values(KEYS+['date']).reset_index(drop=True),revealed,check_dtype=False)
    # Validate all canonical run outputs against the handover hashes, without requiring old status docs to remain unchanged.
    old_checks=ROOT/'reports/final_experiments'/run.name/'artifact_checksums.json'
    if old_checks.exists():
        for rel,digest in json.loads(old_checks.read_text(encoding='utf-8')).items():
            file=ROOT/rel
            if file.is_relative_to(run) and sha256(file)!=digest:
                raise ValueError(f'Completed result artifact changed: {rel}')
    inputs=set(loader.config.data_dir.glob('*.csv'))
    inputs.update(f for f in run.rglob('*') if f.is_file() and f.suffix in {'.csv','.parquet','.json','.jsonl','.sha256'})
    inputs.update((ROOT/'models/phase6').glob('*_final.joblib'))
    inputs.update([ROOT/'data/processed/historical_long.parquet',ROOT/'docs/PHASE8_PROTOCOL.md',
                   ROOT/'configs/experiments/final.yaml',ROOT/'configs/backtesting.yaml',
                   ROOT/'configs/models/experiment.yaml',ROOT/'results/forecasting/selected_params.json',
                   ROOT/'src/baselines.py',ROOT/'reference/vn2_original/vn2-inventory-competition/vn2_benchmark.py'])
    # Catalogue prior result tables/artifacts, but do not mix their cost conditions into official rows.
    for folder in ['results/baselines','results/forecasting','results/policy_validation',
                   f'results/ablation/{run.name}',f'results/sensitivity/{run.name}']:
        inputs.update(f for f in (ROOT/folder).glob('*') if f.is_file() and f.suffix in {'.csv','.json','.parquet'})
    if include_validation:
        inputs.update((ROOT/'models/phase6').glob('*.joblib'))
    inputs.update([ROOT/'database/schema.sql',ROOT/'src/database.py',Path(__file__)])
    hashes={f.relative_to(ROOT).as_posix():sha256(f) for f in sorted(inputs)}
    options={'source_run':run.name,'include_validation':include_validation,'schema_version':1}
    fingerprint=hashlib.sha256(_json({'hashes':hashes,'options':options}).encode()).hexdigest()
    batch='phase9:'+fingerprint
    db=initialize(db_path)
    with connect(db) as connection:
        existing=connection.execute('SELECT fingerprint,summary_json FROM ImportBatches').fetchall()
        if existing:
            if len(existing)!=1 or existing[0]['fingerprint']!=fingerprint:
                raise ValueError('Different input snapshot/options: use a new DB; existing records are immutable')
            audit=json.loads(existing[0]['summary_json'])
            _verify_counts(connection,audit['counts'])
            if reference_hashes()!=before:
                raise ValueError('Reference changed during idempotence check')
            return {**audit,'idempotent_reuse':True}
        with transaction(connection):
            _frame(connection,'ImportBatches',batch_id=batch,fingerprint=fingerprint,
                   imported_at=datetime.now(timezone.utc).isoformat(),options_json=_json(options),summary_json='{}')
            artifacts={}
            for rel,digest in hashes.items():
                kind='raw' if rel.startswith('reference/') and rel.endswith('.csv') else (
                    'model' if rel.endswith('.joblib') else 'processed' if rel.startswith('data/') else
                    'protocol' if rel.startswith(('docs/','configs/')) else 'source' if rel.endswith(('.py','.sql')) else 'generated')
                cursor=connection.execute('INSERT INTO Artifacts(relative_path,sha256,kind,batch_id) VALUES(?,?,?,?)',(rel,digest,kind,batch))
                artifacts[rel]=cursor.lastrowid
            def asset(file: Path) -> int:
                return artifacts[file.relative_to(ROOT).as_posix()]
            calendar=pd.DataFrame({'week_start':pd.date_range('2021-04-12','2024-06-17',freq='W-MON')})
            calendar['split']=np.where(calendar.week_start<=pd.Timestamp(HISTORY_END),'historical',
                                       np.where(calendar.week_start<=pd.Timestamp('2024-06-03'),'official_test','projection'))
            insert_frame(connection,'Weeks',calendar)
            master=historical.master.rename(columns={'Store':'store_id','Product':'product_id','ProductGroup':'product_group',
                   'Division':'division','Department':'department','DepartmentGroup':'department_group','StoreFormat':'store_format','Format':'format_code'})
            master_asset=asset(loader.config.data_dir/'Week 0 - Master.csv')
            for table,key,cols in [('Stores','store_id',['store_id','store_format','format_code']),
                                   ('Products','product_id',['product_id','product_group','division','department','department_group'])]:
                if master.groupby(key)[cols].nunique(dropna=False).max().max()>1:
                    raise ValueError('Master functional dependency conflict')
                rows=master[cols].drop_duplicates();rows['source_artifact_id']=master_asset
                insert_frame(connection,table,rows)
            pairs=historical.template[KEYS].rename(columns={'Store':'store_id','Product':'product_id'}).copy()
            pairs['template_ordinal']=range(len(pairs));pairs['source_artifact_id']=asset(loader.config.data_dir/'Week 0 - Submission Template.csv')
            insert_frame(connection,'StoreProducts',pairs)
            base=observations.rename(columns={'Store':'store_id','Product':'product_id','date':'week_start'})
            sales=base[['store_id','product_id','week_start','split','sales']].rename(columns={'sales':'units'}).copy()
            sales['source_artifact_id']=np.where(sales.split.eq('historical'),asset(loader.sales_path(0)),asset(loader.sales_path(8)))
            insert_frame(connection,'WeeklySales',sales)
            stock=base[['store_id','product_id','week_start','split','in_stock']].copy()
            stock['in_stock']=stock.in_stock.astype('Int64');stock['source_artifact_id']=asset(flags_path)
            insert_frame(connection,'StockAvailability',stock)
            initial=historical.initial_state.rename(columns={'Store':'store_id','Product':'product_id','Start Inventory':'start_inventory',
                'Sales':'served','Missed Sales':'missed_sales','End Inventory':'end_inventory','In Transit W+1':'transit_w1',
                'In Transit W+2':'transit_w2','Holding Cost':'holding_cost','Shortage Cost':'shortage_cost',
                'Cumulative Holding Cost':'cumulative_holding','Cumulative Shortage Cost':'cumulative_shortage'}).copy()
            initial['as_of_week']=HISTORY_END;initial['source_artifact_id']=asset(loader.config.data_dir/'Week 0 - 2024-04-08 - Initial State.csv')
            insert_frame(connection,'RawInitialStates',initial)
            registry={}
            def model(name: str, scope: str) -> str:
                key=(name,scope)
                if key in registry:
                    return registry[key]
                mid=f'{scope}:{name}'
                family='lightgbm' if name.startswith(('lightgbm','quantile')) else 'catboost' if name.startswith('catboost') else 'official' if name=='official' else 'baseline'
                source=ROOT/'configs/models/experiment.yaml' if scope!='algorithm' else ROOT/'src/baselines.py'
                if name=='official':source=ROOT/'reference/vn2_original/vn2-inventory-competition/vn2_benchmark.py'
                _frame(connection,'Models',model_id=mid,name=name,family=family,version_scope=scope,
                       training_cutoff=HISTORY_END if scope=='final' else None,
                       config_json=_json({'selection_evidence':manifest['selection_evidence'],
                           'variant':name,
                           'hyperparameters':json.loads((ROOT/'results/forecasting/selected_params.json').read_text()).get(family,{}),
                           'protocol_config':yaml.safe_load((ROOT/('configs/models/experiment.yaml' if family in {'lightgbm','catboost'} else 'configs/backtesting.yaml')).read_text()),
                           'refits':'frozen final weights' if scope=='final' else 'rolling artifacts' if scope=='rolling_oof' else 'causal weekly algorithm'}),
                       source_artifact_id=asset(source))
                registry[key]=mid
                return mid
            config=manifest['config']; contexts={}
            for e in config['experiments']:
                scope='final' if e['model'].startswith(('lightgbm','catboost')) else 'algorithm'
                mid=model(e['model'],scope)
                params={'coverage':e.get('coverage',4 if e['policy']=='official' else config['point_coverage']),
                        'safety_factor':config['safety_factor'],'quantile':config['quantile']}
                # Preserve the frozen parameter snapshot; some knobs are inactive for a family.
                if e['policy']=='official': params={'coverage':4,'implementation':'native official benchmark'}
                pid=e['policy']+':'+hashlib.sha256(_json(params).encode()).hexdigest()[:16]
                if not connection.execute('SELECT 1 FROM InventoryPolicies WHERE policy_id=?',(pid,)).fetchone():
                    _frame(connection,'InventoryPolicies',policy_id=pid,name=e['policy'],parameters_json=_json(params),source_artifact_id=asset(ROOT/'configs/experiments/final.yaml'))
                rid=f'{run.name}/{e["id"]}'
                _frame(connection,'SimulationRuns',run_id=rid,source_run_id=run.name,experiment_id=e['id'],primary_model_id=mid,policy_id=pid,
                       scope='official_test',flags_mode=e.get('flags','updated'),lead_time=2,review_period=1,holding_rate=.2,shortage_rate=1.,
                       score_start='2024-04-29',score_end='2024-06-03',seed=config['seed'],git_commit=manifest['git_commit'],
                       source_artifact_id=asset(run/'manifest.json'),batch_id=batch)
                _frame(connection,'RunModels',run_id=rid,model_id=mid,policy_id=pid,role='primary')
                contexts[e['id']]=(rid,mid,pid)
            def with_context(rows: pd.DataFrame, context: tuple) -> pd.DataFrame:
                data=rows.rename(columns={'Store':'store_id','Product':'product_id'}).copy()
                data['run_id'],data['model_id'],data['policy_id']=context
                return data
            def predictions(rows: pd.DataFrame, context: tuple, source: Path, *, flags_mode: str='updated') -> None:
                data=with_context(rows.rename(columns={'origin':'forecast_origin'}),context)
                if 'quantile' not in data:data['quantile']=-1.
                data['quantile']=data['quantile'].fillna(-1.)
                if 'prediction_raw' not in data:data['prediction_raw']=None
                if 'fit_cutoff' not in data:
                    data['fit_cutoff']=HISTORY_END if context[1].startswith('final:') else None
                data['fit_cutoff']=pd.to_datetime(data['fit_cutoff'])
                data['flags_available_through']=pd.Timestamp(HISTORY_END) if flags_mode=='frozen_week0' else pd.to_datetime(data.forecast_origin)
                data['source_artifact_id']=asset(source)
                if 'generated_at' not in data:data['generated_at']=None
                insert_frame(connection,'Forecasts',data[['run_id','model_id','policy_id','store_id','product_id','forecast_origin','target_week',
                    'horizon','quantile','prediction','prediction_raw','fit_cutoff','flags_available_through','generated_at','source_artifact_id']])
            point=pd.read_parquet(run/'forecasts.parquet')
            times={pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=w-1):d['time'] for w,d in decisions.items()}
            for exp,g in point.groupby('experiment'):
                g=g.drop(columns='experiment').copy();g['generated_at']=g.origin.map(times)
                mode=next(e.get('flags','updated') for e in config['experiments'] if e['id']==exp)
                predictions(g,contexts[exp],run/'forecasts.parquet',flags_mode=mode)
            qmodel=model('quantile_raw','final');qcontext=(contexts['EXP08'][0],qmodel,contexts['EXP08'][2])
            _frame(connection,'RunModels',run_id=qcontext[0],model_id=qmodel,policy_id=qcontext[2],role='quantile_auxiliary')
            q=pd.read_parquet(run/'quantiles.parquet');q['target_week']=q.origin+pd.to_timedelta(q.horizon*7,unit='D');q['generated_at']=q.origin.map(times)
            predictions(q,qcontext,run/'quantiles.parquet')
            paths=pd.read_parquet(run/'inventory_paths.parquet')
            for exp,g in paths.groupby('experiment'):
                context=contexts[exp]
                states=with_context(g[['Store','Product','Date','End Inventory','Cumulative Holding Cost','Cumulative Shortage Cost']].rename(
                    columns={'Date':'as_of_week','End Inventory':'end_inventory','Cumulative Holding Cost':'cumulative_holding','Cumulative Shortage Cost':'cumulative_shortage'}),context)
                states['source_artifact_id']=asset(run/'inventory_paths.parquet');insert_frame(connection,'InventoryStates',states)
                for offset in [1,2]:
                    pipeline=with_context(g[['Store','Product','Date',f'In Transit W+{offset}']].rename(columns={'Date':'as_of_week',f'In Transit W+{offset}':'quantity'}),context)
                    pipeline['arrival_week']=pipeline.as_of_week+pd.Timedelta(weeks=offset)
                    insert_frame(connection,'InventoryPipeline',pipeline.drop(columns=['model_id','policy_id']))
                result=with_context(g[['Store','Product','Date','Week','Receipts','Start Inventory','Sales','Missed Sales','Holding Cost','Shortage Cost']].rename(columns={
                    'Date':'week_start','Week':'simulation_week','Receipts':'receipts','Start Inventory':'start_inventory','Sales':'served','Missed Sales':'lost_sales',
                    'Holding Cost':'holding_cost','Shortage Cost':'shortage_cost'}),context)
                result['demand']=result.served+result.lost_sales;result['source_artifact_id']=asset(run/'inventory_paths.parquet')
                insert_frame(connection,'SimulationResults',result)
                for week,d in decisions.items():
                    if week>6:continue
                    file=next((run/'orders'/exp).glob(f'Week {week} - *.csv'))
                    raw_order=pd.read_csv(file)
                    if list(raw_order.columns[:2])!=KEYS or len(raw_order.columns)!=3:
                        raise ValueError('Unexpected submission schema')
                    orders=with_context(raw_order.rename(columns={raw_order.columns[2]:'quantity'}),context)
                    date=pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=week)
                    orders['decision_week']=date;orders['forecast_origin']=date-pd.Timedelta(weeks=1);orders['arrival_week']=date+pd.Timedelta(weeks=2)
                    orders['recorded_at']=d['time'];orders['status']='simulated';orders['source_artifact_id']=asset(file)
                    insert_frame(connection,'PurchaseOrders',orders)
            if include_validation:
                policy='forecast_only'
                _frame(connection,'InventoryPolicies',policy_id=policy,name='not_applicable',parameters_json='{}',source_artifact_id=asset(ROOT/'configs/backtesting.yaml'))
                for folder,phase in [('baselines','phase5'),('forecasting','phase6')]:
                    file=ROOT/'results'/folder/'oof_predictions.parquet'
                    for name,g in pd.read_parquet(file).groupby('model'):
                        mid=model(name,'rolling_oof' if phase=='phase6' else 'algorithm');rid=f'{phase}:historical_oof/{name}'
                        _frame(connection,'SimulationRuns',run_id=rid,source_run_id=f'{phase}:historical_oof',experiment_id=name,primary_model_id=mid,policy_id=policy,
                               scope='historical_oof',flags_mode='historical',score_start=_date(g.target_week.min()),score_end=_date(g.target_week.max()),
                               source_artifact_id=asset(ROOT/'results'/folder/'summary.json'),batch_id=batch)
                        _frame(connection,'RunModels',run_id=rid,model_id=mid,policy_id=policy,role='primary')
                        context=(rid,mid,policy);contexts[f'{phase}:{name}']=context
                        if 'training_cutoff' in g:g=g.rename(columns={'training_cutoff':'fit_cutoff'})
                        predictions(g,context,file)
            # Trusted local bundles only. Registry stores metadata/hash, never pickled blobs in SQL.
            for file in sorted(inputs):
                if file.suffix!='.joblib':continue
                bundle=load_bundle(file)
                name=file.name.split('_h')[0]
                scope='final' if file.stem.endswith('_final') else 'rolling_oof'
                if name.startswith('quantile'):
                    name='quantile_raw' if scope=='final' else 'lightgbm_quantile_'+name.removeprefix('quantile')
                mid=model(name,scope)
                horizon=int(file.name.split('_h')[1].split('_')[0])
                _frame(connection,'ModelArtifacts',model_id=mid,artifact_id=asset(file),horizon=horizon,fit_cutoff=_date(bundle['cutoff']))
            _import_metrics(connection,run,contexts,qcontext,asset,include_validation)
            # Every source used by a result is reachable via run provenance; also attach cross-phase diagnostic artifacts.
            result_assets=[v for k,v in artifacts.items() if k.startswith(('results/','configs/','docs/'))]
            for context in contexts.values():
                connection.executemany('INSERT INTO RunArtifacts(run_id,artifact_id) VALUES(?,?)',((context[0],a) for a in result_assets))
            audit=_reconcile(connection,observations,paths,point,q,run,include_validation)
            audit.update(batch_id=batch,fingerprint=fingerprint,source_run_id=run.name,include_validation=include_validation,
                         reference_unchanged=reference_hashes()==before,input_artifacts=len(hashes),idempotent_reuse=False)
            if not audit['reference_unchanged'] or any(sha256(ROOT/k)!=v for k,v in hashes.items()):
                raise ValueError('An input changed during import; rollback')
            connection.execute('UPDATE ImportBatches SET summary_json=? WHERE batch_id=?',(_json(audit),batch))
        LOGGER.info('Imported %s; counts=%s',batch,audit['counts'])
    return audit


def _import_metrics(connection: sqlite3.Connection, run: Path, contexts: dict, qcontext: tuple,
                    asset, include_validation: bool) -> None:
    """Persist published metric values with their exact scope/horizon, not a generic score."""
    def metric(context, name, value, scope, source, start, end, h=0, q=-1., n=None, unit='ratio'):
        if pd.isna(value):value=None
        _frame(connection,'ExperimentMetrics',run_id=context[0],model_id=context[1],policy_id=context[2],metric_name=name,
            scope=scope,horizon=h,quantile=q,period_start=start,period_end=end,value=value,unit=unit,sample_count=n,source_artifact_id=asset(source))
    comparison=run/'comparison.csv'
    units={'score':'EUR','holding_cost':'EUR','shortage_cost':'EUR','setup':'EUR','lost_sales':'units','average_inventory':'units/SKU-week','total_orders_weeks1_6':'units'}
    for row in pd.read_csv(comparison).to_dict('records'):
        for name in ['score','setup','holding_cost','shortage_cost','lost_sales','fill_rate','stockout_rate','average_inventory','total_orders_weeks1_6','cost_reduction']:
            scope='setup' if name=='setup' else 'official_score'
            start,end=('2024-04-15','2024-04-22') if scope=='setup' else ('2024-04-15','2024-05-20') if name=='total_orders_weeks1_6' else ('2024-04-29','2024-06-03')
            metric(contexts[row['experiment']],name,row[name],scope,comparison,start,end,unit=units.get(name,'ratio'))
    for filename in ['forecast_metrics_overall.csv','forecast_metrics_horizon.csv']:
        file=run/filename
        for row in pd.read_csv(file).to_dict('records'):
            h=int(row.get('horizon',0));start=_date(pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=h or 1));end=_date(pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=(h+5) if h else 8))
            for name in ['MAE','RMSE','WAPE','Bias','MASE']:
                metric(contexts[row['model']],name,row[name],'forecast',file,start,end,h,n=int(row['n']),unit='ratio' if name in ['WAPE','MASE'] else 'units')
    file=run/'quantile_metrics.csv'
    for row in pd.read_csv(file).to_dict('records'):
        h=int(row['horizon']);start=_date(pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=h));end=_date(pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=h+5))
        for name in ['pinball','coverage']:
            metric(qcontext,name,row[name],'quantile',file,start,end,h,float(row['quantile']),3594,'units' if name=='pinball' else 'ratio')
    if include_validation:
        for folder,phase in [('baselines','phase5'),('forecasting','phase6')]:
            for filename in ['metrics_overall.csv','metrics_horizon.csv']:
                file=ROOT/'results'/folder/filename
                for row in pd.read_csv(file).to_dict('records'):
                    key=f'{phase}:{row["model"]}'
                    if key not in contexts:
                        if phase=='phase6' and f'phase5:{row["model"]}' in contexts:
                            # Phase6 metric CSVs repeat baseline comparisons. Canonical values are imported from Phase5.
                            continue
                        raise ValueError(f'Metric has no forecast context: {key}')
                    h=int(row.get('horizon',0));context=contexts[key]
                    bounds=connection.execute('SELECT MIN(target_week),MAX(target_week) FROM Forecasts WHERE run_id=? AND (?=0 OR horizon=?)',(context[0],h,h)).fetchone()
                    for name in ['MAE','RMSE','WAPE','Bias','MASE']:
                        metric(context,name,row[name],'historical_oof',file,*bounds,h,n=int(row['n']),unit='ratio' if name in ['WAPE','MASE'] else 'units')


def _verify_counts(connection: sqlite3.Connection, counts: dict) -> None:
    for table,expected in counts.items():
        if table not in TABLES or connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]!=expected:
            raise ValueError(f'Database count changed: {table}')
    if connection.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or connection.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('SQLite integrity check failed')


def _reconcile(connection: sqlite3.Connection, observations: pd.DataFrame, paths: pd.DataFrame,
               point: pd.DataFrame, quantiles: pd.DataFrame, run: Path, include_validation: bool) -> dict:
    """Compare actual keys and values, not merely counts or a hardcoded benchmark total."""
    expected=observations.rename(columns={'Store':'store_id','Product':'product_id','date':'week_start','sales':'units'})
    cols=['store_id','product_id','week_start','split','units','in_stock']
    expected=expected[cols].copy();expected.week_start=expected.week_start.dt.strftime('%Y-%m-%d');expected.in_stock=expected.in_stock.astype('Int64')
    actual=pd.read_sql_query('SELECT s.store_id,s.product_id,s.week_start,s.split,s.units,a.in_stock FROM WeeklySales s JOIN StockAvailability a USING(store_id,product_id,week_start)',connection)
    pd.testing.assert_frame_equal(expected.sort_values(cols[:3]).reset_index(drop=True),actual[cols].sort_values(cols[:3]).reset_index(drop=True),check_dtype=False)
    comparisons=pd.read_csv(run/'comparison.csv').set_index('experiment')
    totals=pd.read_sql_query('SELECT * FROM RunCostSummary',connection)
    for row in totals.to_dict('records'):
        source=comparisons.loc[row['run_id'].rsplit('/',1)[1]]
        for name,col in [('total_cost','score'),('holding_cost','holding_cost'),('shortage_cost','shortage_cost'),('lost_sales','lost_sales'),('fill_rate','fill_rate'),('average_inventory','average_inventory')]:
            if not np.isclose(row[name],source[col],rtol=0,atol=1e-8):raise ValueError(f'Cost mismatch {row["run_id"]}/{name}')
    # Per-key generated records must match their source; align by stable keys.
    got=pd.read_sql_query('''SELECT r.run_id,r.store_id AS Store,r.product_id AS Product,r.week_start AS Date,r.receipts AS Receipts,
        r.start_inventory AS "Start Inventory",r.served AS Sales,r.lost_sales AS "Missed Sales",s.end_inventory AS "End Inventory",
        r.holding_cost AS "Holding Cost",r.shortage_cost AS "Shortage Cost"
        FROM SimulationResults r JOIN InventoryStates s ON s.run_id=r.run_id AND s.store_id=r.store_id AND s.product_id=r.product_id AND s.as_of_week=r.week_start''',connection)
    got['experiment']=got.run_id.str.rsplit('/',n=1).str[-1];got=got.drop(columns='run_id')
    expected_paths=paths[got.columns].copy();expected_paths.Date=expected_paths.Date.dt.strftime('%Y-%m-%d')
    sort=['experiment','Store','Product','Date']
    pd.testing.assert_frame_equal(got.sort_values(sort).reset_index(drop=True),expected_paths.sort_values(sort).reset_index(drop=True),check_dtype=False,atol=1e-9,rtol=0)
    fc=pd.read_sql_query('''SELECT run_id,store_id AS Store,product_id AS Product,forecast_origin AS origin,horizon,target_week,prediction
        FROM Forecasts WHERE quantile=-1 AND run_id LIKE ?''',connection,params=(run.name+'/%',))
    fc['experiment']=fc.run_id.str.rsplit('/',n=1).str[-1];fc=fc.drop(columns='run_id')
    exp=point[fc.columns].copy();exp.origin=exp.origin.dt.strftime('%Y-%m-%d');exp.target_week=exp.target_week.dt.strftime('%Y-%m-%d')
    sort=['experiment','Store','Product','origin','horizon']
    pd.testing.assert_frame_equal(fc.sort_values(sort).reset_index(drop=True),exp.sort_values(sort).reset_index(drop=True),check_dtype=False,atol=0,rtol=0)
    qgot=pd.read_sql_query('''SELECT store_id AS Store,product_id AS Product,forecast_origin AS origin,horizon,quantile,prediction
        FROM Forecasts WHERE run_id=? AND quantile>0''',connection,params=(run.name+'/EXP08',))
    qexp=quantiles[qgot.columns].copy();qexp.origin=qexp.origin.dt.strftime('%Y-%m-%d')
    qsort=['Store','Product','origin','horizon','quantile']
    pd.testing.assert_frame_equal(qgot.sort_values(qsort).reset_index(drop=True),qexp.sort_values(qsort).reset_index(drop=True),check_dtype=False,atol=0,rtol=0)
    if include_validation:
        for folder,phase in [('baselines','phase5'),('forecasting','phase6')]:
            source=pd.read_parquet(ROOT/'results'/folder/'oof_predictions.parquet')
            for name,g in source.groupby('model'):
                cols=['Store','Product','forecast_origin','target_week','horizon','prediction','quantile','fit_cutoff','prediction_raw']
                target=g.rename(columns={'training_cutoff':'fit_cutoff'}).copy()
                if 'quantile' not in target:target['quantile']=-1.
                target['quantile']=target['quantile'].fillna(-1.)
                if 'prediction_raw' not in target:target['prediction_raw']=np.nan
                for col in ['forecast_origin','target_week','fit_cutoff']:target[col]=pd.to_datetime(target[col]).dt.strftime('%Y-%m-%d')
                actual_oof=pd.read_sql_query('''SELECT store_id AS Store,product_id AS Product,forecast_origin,target_week,horizon,prediction,quantile,fit_cutoff,prediction_raw
                    FROM Forecasts WHERE run_id=?''',connection,params=(f'{phase}:historical_oof/{name}',))
                actual_oof['prediction_raw']=pd.to_numeric(actual_oof['prediction_raw'])
                keys=['Store','Product','forecast_origin','horizon']
                pd.testing.assert_frame_equal(actual_oof[cols].sort_values(keys).reset_index(drop=True),target[cols].sort_values(keys).reset_index(drop=True),check_dtype=False,atol=0,rtol=0)
    if connection.execute('''SELECT COUNT(*) FROM PurchaseOrders o JOIN SimulationResults r ON r.run_id=o.run_id AND r.store_id=o.store_id AND r.product_id=o.product_id AND r.week_start=o.decision_week
        WHERE o.quantity<0 OR r.simulation_week>6''').fetchone()[0]:
        raise ValueError('Invalid order decision window')
    if connection.execute('SELECT COUNT(*) FROM SimulationResults r JOIN InventoryStates s ON s.run_id=r.run_id AND s.store_id=r.store_id AND s.product_id=r.product_id AND s.as_of_week=r.week_start WHERE r.start_inventory-r.served<>s.end_inventory').fetchone()[0]:
        raise ValueError('Inventory conservation failed')
    if connection.execute("SELECT COUNT(*) FROM PurchaseOrders o JOIN SimulationRuns r USING(run_id) WHERE julianday(arrival_week)-julianday(decision_week)<>7*r.lead_time").fetchone()[0]:
        raise ValueError('Order lead time mismatch')
    # Recompute key forecast metrics directly from SQL and compare stored metric CSV values.
    metric_diffs=[]
    sums={}
    aggregated=connection.execute('''SELECT f.run_id,f.model_id,f.horizon,COUNT(*),SUM(ABS(f.prediction-s.units)),
            SUM((f.prediction-s.units)*(f.prediction-s.units)),SUM(s.units),SUM(f.prediction-s.units)
            FROM Forecasts f JOIN WeeklySales s ON s.store_id=f.store_id AND s.product_id=f.product_id AND s.week_start=f.target_week
            WHERE f.quantile=-1 AND f.prediction IS NOT NULL AND s.units IS NOT NULL
            GROUP BY f.run_id,f.model_id,f.horizon''').fetchall()
    for row in aggregated:
        values=np.array(tuple(row)[3:],dtype=float)
        sums[tuple(row)[:3]]=values
        pooled=(row[0],row[1],0)
        sums[pooled]=sums.get(pooled,np.zeros(5))+values
    for row in connection.execute("SELECT * FROM ExperimentMetrics WHERE metric_name IN ('MAE','RMSE','WAPE','Bias') AND scope IN ('forecast','historical_oof')"):
        n,absolute,squared,actual_sum,error=sums[row['run_id'],row['model_id'],row['horizon']]
        calculated={'MAE':absolute/n,'RMSE':np.sqrt(squared/n),'WAPE':absolute/actual_sum if actual_sum else np.nan,'Bias':error/n}[row['metric_name']]
        if not np.isclose(calculated,row['value'],rtol=0,atol=1e-8) or n!=row['sample_count']:
            raise ValueError('Forecast metric reconciliation failed')
        metric_diffs.append(abs(calculated-row['value']))
    counts={table:connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] for table in sorted(TABLES)}
    expected_forecasts=len(point)+len(quantiles)+(546288+751146 if include_validation else 0)
    if counts['Forecasts']!=expected_forecasts or counts['Stores']!=67 or counts['Products']!=297 or counts['StoreProducts']!=599:
        raise ValueError('Unexpected coverage')
    _verify_counts(connection,counts)
    return {'status':'passed','counts':counts,'observation_values_match':True,'official_per_sku_week_values_match':True,
            'official_point_forecasts_match':True,'cost_summary_matches':True,'metric_values_recomputed':len(metric_diffs),
            'max_metric_abs_difference':max(metric_diffs),'integrity_check':'ok','foreign_key_violations':0}
