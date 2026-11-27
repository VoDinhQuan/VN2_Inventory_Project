"""Run frozen research stages in a new sandbox; never overwrite canonical artifacts."""
from pathlib import Path
import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import uuid
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import yaml
from src.config import ROOT
from src.data_audit import reference_hashes,sha256
from src.qa import completed_run,verify_completed,validate_frozen_training_config,require


STAGES={'data':'run_data_audit.py','features':'build_feature_samples.py','eda':'run_eda.py',
        'baselines':'run_baselines.py','train':'train_models.py','evaluate':'evaluate_forecasts.py',
        'policies':'optimize_policies.py'}


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python',type=Path,default=Path(sys.executable),help='New environment interpreter')
    parser.add_argument('--stages',nargs='+',choices=list(STAGES),default=['data','baselines','train','evaluate'])
    parser.add_argument('--output-dir',type=Path,help='Must not exist, or be empty; default reports/qa/work/new UUID')
    args=parser.parse_args()
    before=reference_hashes();run=completed_run();verify_completed(run)
    m=json.loads((run/'manifest.json').read_text(encoding='utf-8'))
    destination=(args.output_dir or ROOT/'reports/qa/work'/('reproduce_'+uuid.uuid4().hex[:10])).resolve()
    require(destination.is_relative_to(ROOT/'reports/qa/work'),'Reproduction sandbox must stay under reports/qa/work')
    require(not destination.exists() or not any(destination.iterdir()),'Refusing overwrite of existing reproduction output')
    destination.mkdir(parents=True,exist_ok=True)
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    archive=subprocess.check_output(['git','archive','--format=tar',commit],cwd=ROOT)
    with tarfile.open(fileobj=io.BytesIO(archive)) as handle:
        for member in handle.getmembers():
            require(not (member.issym() or member.islnk()) and (destination/member.name).resolve().is_relative_to(destination),'Unsafe git archive member')
        handle.extractall(destination,filter='data')
    # Archive preserves Git-normalized bytes; restore verified frozen bytes where byte hashes matter.
    for relative,digest in m['source_hashes'].items():
        require(sha256(ROOT/relative)==digest,'Frozen research code changed')
        target=destination/relative;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/relative,target)
    for relative in ['docs/EXPERIMENT_PROTOCOL.md','docs/PHASE6_PROTOCOL.md','docs/PHASE7_PROTOCOL.md']:
        shutil.copy2(ROOT/relative,destination/relative)
    for relative,digest in before.items():
        target=destination/relative;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/relative,target);require(sha256(target)==digest,'Reference copy hash mismatch')
    config=yaml.safe_load((destination/'configs/models/experiment.yaml').read_text())
    validate_frozen_training_config(config)
    environment={k:v for k,v in os.environ.items() if not k.upper().startswith(('PYTHON','VN2_'))}
    environment['PYTHONUTF8']='1'
    stages=[];started=time.perf_counter()
    for stage in args.stages:
        tick=time.perf_counter()
        result=subprocess.run([str(args.python.resolve()),str(destination/'scripts'/STAGES[stage])],cwd=destination,
                              env=environment,capture_output=True,text=True,encoding='utf-8',timeout=1800)
        log=destination/f'qa_{stage}.log';log.write_text(result.stdout+result.stderr,encoding='utf-8')
        stages.append({'stage':stage,'exit_code':result.returncode,'seconds':time.perf_counter()-tick,'log':str(log.relative_to(ROOT))})
        print(stage,'exit',result.returncode,'seconds',round(stages[-1]['seconds'],2),flush=True)
        require(result.returncode==0,f'Isolated stage failed: {stage}; see {log}')
    comparisons={}
    for folder in ['baselines','forecasting']:
        new=destination/'results'/folder/'oof_predictions.parquet'
        if not new.exists():continue
        original=ROOT/'results'/folder/'oof_predictions.parquet'
        left=pd.read_parquet(original);right=pd.read_parquet(new)
        keys=['model','Store','Product','forecast_origin','horizon']
        left=left.sort_values(keys).reset_index(drop=True);right=right.sort_values(keys).reset_index(drop=True)
        require(len(left)==len(right),'Reproduction OOF row count differs')
        pd.testing.assert_frame_equal(left[keys+['target_week','actual']],right[keys+['target_week','actual']],check_dtype=False)
        diff=float(np.max(np.abs(left.prediction.to_numpy()-right.prediction.to_numpy())))
        require(diff<1e-9,'OOF predictions differ beyond declared tolerance')
        comparisons[folder]={'rows':len(left),'max_prediction_absolute_difference':diff}
    new_params=destination/'results/forecasting/selected_params.json'
    if new_params.exists():
        require(json.loads(new_params.read_text())==json.loads((ROOT/'results/forecasting/selected_params.json').read_text()),'Reproduced HPO params differ')
        comparisons['hyperparameters_identical']=True
        comparisons['completed_optuna_trials']={}
        for family in ['lightgbm','catboost']:
            trials=pd.read_csv(destination/f'results/forecasting/optuna_{family}.csv')
            require(len(trials)==config['trials_per_family'] and trials.state.eq('COMPLETE').all(),'Soft HPO timeout changed trial count; do not claim full protocol reproduction')
            comparisons['completed_optuna_trials'][family]=len(trials)
    require(before==reference_hashes(),'Original reference changed during reproduction')
    report={'status':'passed','python':str(args.python.resolve()),'source_commit':commit,'sandbox':str(destination.relative_to(ROOT)),
            'source_bytes':'Git archive plus SHA-verified frozen byte overlay; data copied from supplied reference bundle',
            'stages':stages,'comparisons':comparisons,'seconds':time.perf_counter()-started,'original_reference_unchanged':True,
            'official_test_rerun':False,'note':'No Official Test decisions; research outputs exist only in sandbox. Not a bare git-clone-only reconstruction.'}
    file=ROOT/'reports/qa/isolated_reproduction.json';file.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)


if __name__=='__main__':main()
