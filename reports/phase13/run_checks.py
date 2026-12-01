"""Phase13 read-only V1 audit orchestration; outputs isolated from frozen V1 reports."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import logging
import subprocess
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.config import ROOT
from scripts.run_all_checks import dashboard_smoke
from capture_baseline import digest

OUT=ROOT/'reports/phase13/checks'


def main() -> None:
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    if OUT.exists():raise FileExistsError('Never overwrite Phase13 check evidence')
    OUT.mkdir(parents=True);checks=[];start=time.perf_counter()
    def command(name: str,cmd: list[str],timeout: int=1200) -> None:
        tick=time.perf_counter()
        try:
            result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=timeout)
            (OUT/(name+'.log')).write_text(result.stdout+result.stderr,encoding='utf-8')
            checks.append({'name':name,'status':'passed' if result.returncode==0 else 'failed','exit_code':result.returncode,'seconds':time.perf_counter()-tick})
        except Exception as error:checks.append({'name':name,'status':'failed','error':str(error),'seconds':time.perf_counter()-tick})
        logging.info('%s: %s',name,checks[-1]['status'])
    command('dependencies',[sys.executable,'-m','pip','check'])
    for name in ['provenance','research','parity','database','security']:
        command(name,[sys.executable,str(ROOT/'scripts/run_all_checks.py'),'--worker',name,'--output-dir',str(OUT)])
    command('types',[sys.executable,'-m','mypy','dashboard','src/qa.py','src/feature_panel_v2.py','src/repositories/validated_import.py',
                     '--ignore-missing-imports','--follow-imports=silent','--explicit-package-bases','--cache-dir',str(OUT/'mypy_cache')])
    command('pytest',[sys.executable,'-m','pytest','-q','--junitxml='+str(OUT/'tests.xml')])
    tick=time.perf_counter()
    try:
        smoke=dashboard_smoke(OUT);checks.append({'name':'dashboard','status':'passed','interactions':smoke['checks_count'],'seconds':time.perf_counter()-tick})
    except Exception as error:checks.append({'name':'dashboard','status':'failed','error':str(error),'seconds':time.perf_counter()-tick})
    baseline=json.loads((ROOT/'reports/phase13/baseline_snapshot.json').read_text(encoding='utf-8'))
    changed=[p for p,item in baseline['files'].items() if not (ROOT/p).is_file() or digest(ROOT/p)!=item['sha256']]
    allowed={'PROJECT_STATUS.md','CHANGELOG.md'}
    unexpected=[p for p in changed if p not in allowed]
    checks.append({'name':'v1_byte_integrity','status':'failed' if unexpected else 'passed','changed':changed,'unexpected':unexpected})
    report={'checked_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'status':'passed' if all(c['status']=='passed' for c in checks) else 'failed',
            'checks':checks,'seconds':time.perf_counter()-start,'official_test_scope':'V1 saved orders for simulator parity only; no proposed orders or selection',
            'new_training_or_hpo_experiment':False,'v1_pointer_or_report_outputs_rewritten':False,'clean_environment_rebuilt_in_phase13':False}
    (OUT/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    logging.info('Phase13 checks: %s, %.2fs',report['status'],report['seconds'])
    if report['status']!='passed':raise SystemExit(1)


if __name__=='__main__':main()
