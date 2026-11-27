"""Frozen experiment manifests and append-only hash-chain decision journals."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json,subprocess,uuid
import sys,platform,importlib.metadata
from .config import ROOT
from .data_audit import sha256,reference_hashes


def freeze_experiment(config_path: Path,preflight: dict) -> Path:
    """Write a unique run manifest before any new-policy test decisions."""
    import yaml
    if not all(sha256(ROOT/k)==v for k,v in preflight['source_hashes'].items()):
        raise ValueError('Source changed after preflight; rerun preflight before freeze')
    now=datetime.now(ZoneInfo('Asia/Saigon'))
    run=ROOT/'results/official_test'/(now.strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:8])
    run.mkdir(parents=True,exist_ok=False)
    commit=subprocess.run(['git','rev-parse','HEAD'],cwd=ROOT,capture_output=True,text=True)
    if commit.returncode: raise RuntimeError('Create local source snapshot commit before freeze')
    files=[*ROOT.glob('src/**/*.py'),*ROOT.glob('scripts/*.py'),*ROOT.glob('configs/**/*.yaml'),ROOT/'docs/PHASE8_PROTOCOL.md']
    manifest={'created_at':now.isoformat(),'git_commit':commit.stdout.strip(),
        'environment':{'python':sys.version,'executable':sys.executable,'platform':platform.platform(),
                       'libraries':{name:importlib.metadata.version(name) for name in ['numpy','pandas','lightgbm','catboost','optuna']}},
        'prior_phase8_runs':[str(p.relative_to(ROOT)) for p in (ROOT/'results/official_test').glob('*/manifest.json')],
        'metrics':{'primary':'Total Cost Week3–8','secondary':['setup Week1–2','holding','shortage','lost sales','fill rate','stockout rate','average ending inventory','total orders','cost reduction'],
                   'forecast':['MAE','RMSE','WAPE','Bias','MASE','finite support counts'],'statistical_inference':'descriptive only; no row-independent bootstrap'},
        'git_status':subprocess.run(['git','status','--short'],cwd=ROOT,capture_output=True,text=True).stdout,
        'config':yaml.safe_load(config_path.read_text()),'preflight':preflight,
        'source_hashes':{p.relative_to(ROOT).as_posix():sha256(p) for p in files},'data_hashes':reference_hashes(),
        'models':{p.relative_to(ROOT).as_posix():sha256(p) for p in (ROOT/'models/phase6').glob('*_final.joblib')},
        'selection_evidence':{str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/'results/forecasting/selected_params.json',ROOT/'results/policy_validation/selected_before_evaluation.json',ROOT/'docs/BASELINE_REPORT.md']},
        'rationale_file':'docs/PHASE8_PROTOCOL.md','prior_test_exposure':'Fixed official benchmark reproduction, audit and parity in earlier phases; no proposed-policy selection on Official Test.'}
    path=run/'manifest.json'; path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (run/'manifest.sha256').write_text(sha256(path),encoding='ascii')
    return run


def verify_frozen(run: Path) -> dict:
    """Reject modified source/config/model/manifest before continuing a run."""
    if sha256(run/'manifest.json')!=(run/'manifest.sha256').read_text(): raise ValueError('Manifest changed')
    m=json.loads((run/'manifest.json').read_text(encoding='utf-8'))
    for group in ['source_hashes','models']:
        if not all(sha256(ROOT/k)==v for k,v in m[group].items()): raise ValueError(f'Frozen {group} changed')
    if reference_hashes()!=m['data_hashes']: raise ValueError('Raw reference changed')
    return m


def append_event(run: Path,event: dict) -> None:
    """Hash-linked durable append; not a tamper-proof external timestamp service."""
    path=run/'events.jsonl'; previous='0'*64
    if path.exists(): previous=json.loads(path.read_text(encoding='utf-8').splitlines()[-1])['hash']
    body={**event,'time':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'previous_hash':previous}
    body['hash']=hashlib.sha256(json.dumps(body,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    with path.open('a',encoding='utf-8') as handle:
        handle.write(json.dumps(body,ensure_ascii=False)+'\n'); handle.flush()
