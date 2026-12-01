"""Read/static-inspect V1 and run small isolated contract probes, not V2 experiments."""
from __future__ import annotations
from pathlib import Path
import ast
import json
import subprocess
import sys
import tempfile
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np
import pandas as pd
import yaml
from src.config import ROOT
from src.data_audit import sha256
from src.forecasting import feature_panel
from src.feature_pipeline import FeaturePipeline
from src.model_training import fit_model
from src.repositories.importer import _journal
from src.experiment_tracking import append_event
from src.data_loader import week_date
from src.qa import strict_journal,validate_frozen_training_config

OUT=ROOT/'reports/phase13'


def main() -> None:
    start=time.perf_counter();baseline=json.loads((OUT/'baseline_snapshot.json').read_text(encoding='utf-8'))
    records=[];by_domain={}
    for relative,item in baseline['files'].items():
        by_domain[item['domain']]=by_domain.get(item['domain'],0)+1
        path=ROOT/relative
        if path.suffix not in {'.py','.md','.mmd','.yaml','.toml','.sql','.ipynb','.json'}:continue
        text=path.read_text(encoding='utf-8-sig');row={'path':relative,'sha256':sha256(path),'lines':len(text.splitlines())}
        if path.suffix=='.py':
            tree=ast.parse(text)
            row['definitions']=[{'name':node.name,'line':node.lineno,'end_line':node.end_lineno,'return_annotation':node.returns is not None}
                                for node in ast.walk(tree) if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))]
        elif path.suffix=='.ipynb':
            import nbformat
            book=nbformat.reads(text,as_version=4);nbformat.validate(book)
            for cell in book.cells:
                if cell.cell_type=='code':ast.parse(cell.source)
            row['notebook_code_cells']=sum(c.cell_type=='code' for c in book.cells)
            row['kernel_executed_in_phase13']=False
        elif path.suffix=='.json':json.loads(text)
        elif path.suffix=='.yaml':yaml.safe_load(text)
        records.append(row)
    (OUT/'source_inventory.json').write_text(json.dumps({'domain_file_counts':by_domain,'read_parse_inventory':records},ensure_ascii=False,indent=2),encoding='utf-8')
    probes={'scope':'Synthetic API/unit-contract fixtures only; never VN2 replacement data or V2 forecast evaluation'}
    dates=pd.date_range('2022-01-03',periods=30,freq='W-MON')
    fixture=pd.concat([pd.DataFrame({'Store':1,'Product':p,'date':dates,'sales':np.zeros(30),'in_stock':True,
                    **{k:1 for k in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']}}) for p in [1,2]],ignore_index=True)
    panel=feature_panel(fixture,'raw',False);part=panel.loc[panel.horizon.eq(1)]
    try:
        fit_model(part,dates[24],'catboost',{'depth':3,'learning_rate':.1})
        probes['constant_target_catboost']={'rejected':False}
    except Exception as error:probes['constant_target_catboost']={'rejected':True,'exception':type(error).__name__,'message':str(error)}
    missing=fixture.loc[fixture.Product.eq(1)].copy();missing['sales']=np.arange(30,dtype=float)%3;missing.loc[missing.index[1],'sales']=np.nan
    origin=dates[8]
    vector=feature_panel(missing,'raw',False);vector=vector.loc[vector.forecast_origin.eq(origin)&vector.horizon.eq(1)]
    reference=FeaturePipeline({'method':'raw','scaling':False}).inference(missing,origin)
    probes['missing_adi']={'v1_value':float(vector.adi_asof.iloc[0]),'reference_is_missing':bool(reference.adi_asof.isna().all())}
    config=yaml.safe_load((ROOT/'configs/models/experiment.yaml').read_text(encoding='utf-8'));config['seed']=123
    try:validate_frozen_training_config(config);rejected=False
    except ValueError:rejected=True
    probes['noncanonical_seed_guard']={'modified_seed':123,'guard_rejected':rejected,'factory_seed_static_in_source':2026}
    with tempfile.TemporaryDirectory(prefix='vn2_phase13_journal_') as folder:
        path=Path(folder)
        for week in range(1,9):
            append_event(path,{'event':'decisions_committed','week':week,'order_hashes':{}})
            append_event(path,{'event':'week_revealed_and_simulated','week':week,'date':week_date(week)})
        append_event(path,{'event':'run_completed','parity_passed':True});append_event(path,{'event':'all_stages_completed'})
        try:_journal(path);legacy=True
        except ValueError:legacy=False
        try:strict_journal(path,{'E'},pd.DataFrame({'Store':[1],'Product':[2],'0':[0]}));strict=False
        except ValueError:strict=True
        probes['empty_order_journal']={'legacy_accepts_missing_all_orders':legacy,'strict_guard_rejects':strict}
    # Read-only thesis consistency checks; do not call verifier main, which writes V1 reports.
    from scripts.verify_thesis import verify_table
    tables=json.loads((ROOT/'reports/thesis/table_manifest.json').read_text(encoding='utf-8'))
    for key,item in tables.items():verify_table(key,item)
    bindings=json.loads((ROOT/'reports/thesis/render_bindings.json').read_text(encoding='utf-8'))
    for record in bindings:
        if record['rendered'] not in (ROOT/record['file']).read_text(encoding='utf-8'):raise AssertionError('Thesis binding differs: '+record['key'])
    probes['thesis']={'tables_verified':len(tables),'bindings_verified':len(bindings),'chapters':len(list((ROOT/'reports/thesis').glob('0[1-7]_*.md'))),
                      'defense_question_count':(ROOT/'docs/DEFENSE_QUESTIONS.md').read_text(encoding='utf-8').count('\n## Q')}
    probes['seconds']=time.perf_counter()-start
    (OUT/'contract_probes.json').write_text(json.dumps(probes,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
    config_path=ROOT/'.streamlit/config.toml'
    addon={'note':'UI config is also recoverable from V1 Git tag; explicit checksum supplements main business-file inventory.',
           'path':'.streamlit/config.toml','sha256':sha256(config_path),'git_blob':subprocess.check_output(['git','rev-parse','v1-freeze-20261201:.streamlit/config.toml'],cwd=ROOT,text=True).strip()}
    (OUT/'baseline_config_addendum.json').write_text(json.dumps(addon,indent=2),encoding='utf-8')
    (OUT/'v1_streamlit_config.toml').write_bytes(config_path.read_bytes())
    print(json.dumps({'files_read_parsed':len(records),'probes':probes},ensure_ascii=False))


if __name__=='__main__':main()
