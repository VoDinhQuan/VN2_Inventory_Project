"""Independent read-only checks and physical-schema inventory for Phase9 handover."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import ROOT, KEYS
from src.database import connect, database_path, SCHEMA_PATH
from src.data_loader import VN2DataLoader
from src.data_audit import sha256, reference_hashes
from src.repositories import ExperimentRepository


def verify(db: Path | None = None, output: Path | None = None) -> dict:
    """Inspect stored raw/master/initial/pipeline/orders and artifact checksums without writes."""
    started=time.perf_counter()
    before=reference_hashes()
    target=database_path(db)
    destination=output or ROOT/'reports/database'
    destination.mkdir(parents=True,exist_ok=True)
    loader=VN2DataLoader();source=loader.load_history()
    with connect(target,readonly=True) as c:
        assert c.execute('PRAGMA foreign_keys').fetchone()[0]==1
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
        assert not c.execute('PRAGMA foreign_key_check').fetchall()
        assert c.execute('SELECT schema_sha256 FROM SchemaInfo').fetchone()[0]==sha256(SCHEMA_PATH)
        batches=c.execute('SELECT * FROM ImportBatches').fetchall()
        assert len(batches)==1
        audit=json.loads(batches[0]['summary_json'])
        for table,count in audit['counts'].items():
            assert c.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]==count
        artifacts=c.execute('SELECT * FROM Artifacts').fetchall()
        assert all(sha256(ROOT/r['relative_path'])==r['sha256'] for r in artifacts)
        stored=pd.read_sql_query('''SELECT p.store_id AS Store,p.product_id AS Product,x.product_group AS ProductGroup,
            x.division AS Division,x.department AS Department,x.department_group AS DepartmentGroup,
            s.store_format AS StoreFormat,s.format_code AS Format
            FROM StoreProducts p JOIN Stores s USING(store_id) JOIN Products x USING(product_id)''',c)
        pd.testing.assert_frame_equal(stored.sort_values(KEYS).reset_index(drop=True),source.master.sort_values(KEYS).reset_index(drop=True),check_dtype=False)
        initial=pd.read_sql_query('''SELECT store_id AS Store,product_id AS Product,start_inventory AS "Start Inventory",served AS Sales,
            missed_sales AS "Missed Sales",end_inventory AS "End Inventory",transit_w1 AS "In Transit W+1",transit_w2 AS "In Transit W+2",
            holding_cost AS "Holding Cost",shortage_cost AS "Shortage Cost",cumulative_holding AS "Cumulative Holding Cost",
            cumulative_shortage AS "Cumulative Shortage Cost" FROM RawInitialStates''',c)
        pd.testing.assert_frame_equal(initial.sort_values(KEYS).reset_index(drop=True),source.initial_state.sort_values(KEYS).reset_index(drop=True),check_dtype=False)
        run=ROOT/'results/official_test'/audit['source_run_id']
        paths=pd.read_parquet(run/'inventory_paths.parquet')
        pipeline=pd.read_sql_query('SELECT * FROM InventoryPipeline',c)
        expected=[]
        for offset in [1,2]:
            f=paths[['experiment','Store','Product','Date',f'In Transit W+{offset}']].copy()
            f['run_id']=audit['source_run_id']+'/'+f.experiment
            f['arrival_week']=(f.Date+pd.Timedelta(weeks=offset)).dt.strftime('%Y-%m-%d')
            f.Date=f.Date.dt.strftime('%Y-%m-%d')
            expected.append(f.rename(columns={'Store':'store_id','Product':'product_id','Date':'as_of_week',f'In Transit W+{offset}':'quantity'})[pipeline.columns])
        expected=pd.concat(expected,ignore_index=True)
        keys=['run_id','store_id','product_id','as_of_week','arrival_week']
        pd.testing.assert_frame_equal(pipeline.sort_values(keys).reset_index(drop=True),expected.sort_values(keys).reset_index(drop=True),check_dtype=False)
        cumulative=pd.read_sql_query('SELECT run_id,store_id AS Store,product_id AS Product,as_of_week AS Date,cumulative_holding,cumulative_shortage FROM InventoryStates',c)
        exp=paths.rename(columns={'Cumulative Holding Cost':'cumulative_holding','Cumulative Shortage Cost':'cumulative_shortage'}).copy()
        exp['run_id']=audit['source_run_id']+'/'+exp.experiment;exp.Date=exp.Date.dt.strftime('%Y-%m-%d')
        keys=['run_id','Store','Product','Date']
        pd.testing.assert_frame_equal(cumulative.sort_values(keys).reset_index(drop=True),exp[cumulative.columns].sort_values(keys).reset_index(drop=True),check_dtype=False,rtol=0,atol=0)
        repository=ExperimentRepository(c)
        orders_verified=0
        for file in (run/'orders').rglob('*.csv'):
            raw=pd.read_csv(file);exp_id=file.parent.name;date=file.name.split(' - ')[1]
            rows=repository.orders(audit['source_run_id']+'/'+exp_id,date)
            assert [tuple(r) for r in rows]==list(raw.itertuples(index=False,name=None))
            orders_verified+=1
        # A direct consistency check of costs, inventory conservation and pipeline timing.
        assert c.execute('''SELECT COUNT(*) FROM SimulationResults v JOIN SimulationRuns r USING(run_id)
            JOIN InventoryStates s ON s.run_id=v.run_id AND s.store_id=v.store_id AND s.product_id=v.product_id AND s.as_of_week=v.week_start
            WHERE v.start_inventory-v.served<>s.end_inventory OR v.served<>MIN(v.start_inventory,v.demand)
            OR ABS(v.holding_cost-r.holding_rate*s.end_inventory)>1e-9 OR ABS(v.shortage_cost-r.shortage_rate*v.lost_sales)>1e-9''').fetchone()[0]==0
        assert c.execute('''SELECT COUNT(*) FROM Forecasts f JOIN SimulationRuns r USING(run_id)
            WHERE r.flags_mode='frozen_week0' AND f.flags_available_through>'2024-04-08' ''').fetchone()[0]==0
        assert c.execute('''SELECT COUNT(*) FROM RunModels m JOIN SimulationRuns r USING(run_id)
            WHERE m.role='primary' AND m.model_id<>r.primary_model_id''').fetchone()[0]==0
        costs=pd.read_sql_query('SELECT * FROM RunCostSummary ORDER BY run_id',c)
        costs.to_csv(destination/'run_costs.csv',index=False)
        pd.read_sql_query('''SELECT run_id,week_start,SUM(holding_cost) AS holding_cost,SUM(shortage_cost) AS shortage_cost,
            SUM(holding_cost+shortage_cost) AS total_cost FROM SimulationResults GROUP BY run_id,week_start''',c).to_csv(destination/'weekly_costs.csv',index=False)
        pd.read_sql_query("SELECT * FROM ExperimentMetrics WHERE scope='forecast' ORDER BY run_id,horizon,metric_name",c).to_csv(destination/'forecast_metrics.csv',index=False)
        catalog={}
        objects=c.execute("SELECT name,type,sql FROM sqlite_master WHERE type IN ('table','index','view') ORDER BY type,name").fetchall()
        for obj in objects:
            item=dict(obj)
            if obj['type']=='table':
                table=obj['name'].replace('"','""')
                item['columns']=[dict(r) for r in c.execute(f'PRAGMA table_info("{table}")')]
                item['foreign_keys']=[dict(r) for r in c.execute(f'PRAGMA foreign_key_list("{table}")')]
            catalog[obj['name']]=item
        (destination/'physical_schema.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
        lines=['# Physical schema inventory — introspected SQLite','',
               'Schema PK ordinal >0 là thành phần khóa chính; INTEGER PRIMARY KEY cũng không nullable dù PRAGMA notnull có thể là 0. Composite FK đọc theo id/seq trong JSON.','']
        for name,obj in catalog.items():
            if obj['type']!='table':continue
            lines += [f'## {name}','','| Column | Type | NOT NULL flag | PK ordinal | Default |','|---|---|---|---|---|']
            for r in obj['columns']:lines.append(f'| {r["name"]} | {r["type"]} | {r["notnull"]} | {r["pk"]} | {r["dflt_value"]} |')
            lines += ['','Foreign keys: `'+json.dumps(obj['foreign_keys'],ensure_ascii=False)+'`','']
        (destination/'physical_schema.md').write_text('\n'.join(lines),encoding='utf-8')
        report={'status':'passed','database_relative_path':target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else str(target),
                'batch_id':audit['batch_id'],'counts':audit['counts'],'artifact_checksums_verified':len(artifacts),
                'master_and_raw_initial_values_match':True,'all_pipeline_and_cumulative_values_match':True,
                'submission_files_verified_in_template_order':orders_verified,'cost_formula_and_conservation':True,
                'frozen_flags_cutoff_and_primary_context':True,'foreign_key_violations':0,'integrity_check':'ok'}
    report.update(database_bytes=target.stat().st_size,database_sha256=sha256(target),
                  reference_unchanged=reference_hashes()==before,runtime_seconds=time.perf_counter()-started)
    assert report['reference_unchanged']
    (destination/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    return report


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(args.db,args.output),ensure_ascii=False,indent=2))
