"""Non-destructive QA runner: unique evidence directories, honest exit codes, no training by default."""
from pathlib import Path
from datetime import datetime,timezone
import argparse
import hashlib
import json
import os
import socket
import subprocess
import sys
import time
import uuid
import urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.config import ROOT
from src.data_audit import reference_hashes,sha256
from src.qa import require


def snapshot() -> dict:
    """Only immutable research inputs/results, never changing status or QA outputs."""
    return {'reference':reference_hashes(),'models':{p.relative_to(ROOT).as_posix():sha256(p) for p in (ROOT/'models/phase6').glob('*.joblib')},
            'database_sha256':sha256(ROOT/'database/vn2.sqlite3'),
            'canonical_results':{p.relative_to(ROOT).as_posix():sha256(p) for name in ['baselines','forecasting','policy_validation','official_test']
                                 for p in (ROOT/'results'/name).rglob('*') if p.is_file()}}


def worker(name: str, output: Path) -> dict:
    from src import qa
    if name=='provenance':return qa.verify_completed()
    if name=='research':return qa.research_audit()
    if name=='parity':return qa.fixed_order_parity()
    if name=='security':
        report=qa.security_scan();require(report['status']=='passed','Potential secrets require review; see redacted scan');return report
    if name=='database':
        import pandas as pd
        from src.database import connect
        from src.repositories.importer import _reconcile
        from src.data_loader import VN2DataLoader,to_long
        from scripts.verify_database import verify
        # Existing verifier writes only to this new QA directory; never old manifests.
        independent=verify(output=output/'database')
        run=qa.completed_run();loader=VN2DataLoader();history=loader.load_history().long
        test=loader.load_official_test(allow_official_test=True).rename(columns={'simulation_input_demand':'sales'})
        flags=to_long(loader.read('Week 0 - In Stock.csv','in_stock'),'in_stock')
        observations=pd.concat([history,test.merge(flags,on=['Store','Product','date'],validate='one_to_one')],ignore_index=True)
        with connect(readonly=True) as connection:
            qa.compare_observations(connection,observations.rename(columns={'Store':'store_id','Product':'product_id','date':'week_start','sales':'units'}))
            options=json.loads(connection.execute('SELECT options_json FROM ImportBatches').fetchone()[0])
            facts=_reconcile(connection,observations,pd.read_parquet(run/'inventory_paths.parquet'),pd.read_parquet(run/'forecasts.parquet'),
                             pd.read_parquet(run/'quantiles.parquet'),run,options['include_validation'])
            metrics=qa.database_metrics(connection)
        return {'status':'passed','physical_and_provenance':independent,'fact_reconciliation':facts,'metric_provenance':metrics}
    raise ValueError('Unknown worker')


def dashboard_smoke(output: Path) -> dict:
    """Own localhost server lifecycle; don't reuse, stop or expose somebody else's app."""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    stdout=(output/'server_stdout.log').open('w',encoding='utf-8')
    stderr=(output/'server_stderr.log').open('w',encoding='utf-8')
    process=subprocess.Popen([sys.executable,'-m','streamlit','run',str(ROOT/'dashboard/app.py'),
        '--server.address=127.0.0.1',f'--server.port={port}','--server.enableAgentApi=true','--server.headless=true'],
        cwd=ROOT,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
    base=f'http://127.0.0.1:{port}'
    try:
        ready=False
        for _ in range(100):
            if process.poll() is not None:break
            try:
                ready=urllib.request.urlopen(base+'/_stcore/health',timeout=1).read()==b'ok'
                if ready:break
            except OSError:pass
            time.sleep(.2)
        require(ready,'QA Streamlit test server failed startup')
        result=subprocess.run([sys.executable,str(ROOT/'scripts/smoke_dashboard.py'),'--base-url',base,'--output-dir',str(output)],
                              cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=300)
        (output/'dashboard_client.log').write_text(result.stdout+result.stderr,encoding='utf-8')
        require(result.returncode==0,'Real dashboard smoke failed; inspect client/server logs')
        return json.loads((output/'agent_smoke.json').read_text(encoding='utf-8'))
    finally:
        if process.poll() is None:
            if os.name=='nt':subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],capture_output=True,check=False)
            else:process.terminate()
            process.wait(timeout=20)
        stdout.close();stderr.close()


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--worker',choices=['provenance','research','parity','security','database'])
    parser.add_argument('--output-dir',type=Path)
    parser.add_argument('--skip-dashboard',action='store_true',help='Explicitly record a skipped real-server check')
    parser.add_argument('--skip-tests',action='store_true',help='Not a full acceptance run; skip is recorded')
    args=parser.parse_args();require(__debug__,'Do not run QA under python -O')
    if args.worker:
        require(args.output_dir is not None,'Worker needs evidence directory')
        report=worker(args.worker,args.output_dir)
        (args.output_dir/(args.worker+'.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
        return
    output=(args.output_dir or ROOT/'reports/qa/runs'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'_'+uuid.uuid4().hex[:8])).resolve()
    require(output.is_relative_to(ROOT/'reports/qa'),'QA output must be under reports/qa')
    require(not output.exists() or not any(output.iterdir()),'Never overwrite previous QA evidence')
    output.mkdir(parents=True,exist_ok=True)
    try:before=snapshot()
    except Exception as error:
        failure={'status':'failed','stage':'required_inputs','error':str(error),'python':sys.executable}
        (output/'summary.json').write_text(json.dumps(failure,indent=2),encoding='utf-8')
        raise
    (output/'input_snapshot.json').write_text(json.dumps(before,indent=2),encoding='utf-8')
    checks=[];start=time.perf_counter()
    def command(name: str,cmd: list[str],timeout: int=1200) -> None:
        tick=time.perf_counter();result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=timeout)
        (output/(name+'.log')).write_text(result.stdout+result.stderr,encoding='utf-8')
        checks.append({'name':name,'exit_code':result.returncode,'status':'passed' if result.returncode==0 else 'failed','seconds':time.perf_counter()-tick})
        print(name,checks[-1]['status'],round(checks[-1]['seconds'],2),flush=True)
    try:
        command('dependencies',[sys.executable,'-m','pip','check'])
        for name in ['provenance','research','parity','database','security']:
            command(name,[sys.executable,str(Path(__file__).resolve()),'--worker',name,'--output-dir',str(output)])
        command('types',[sys.executable,'-m','mypy','dashboard','src/qa.py','src/feature_panel_v2.py','src/repositories/validated_import.py',
                         '--ignore-missing-imports','--follow-imports=silent','--explicit-package-bases'])
        if args.skip_tests:checks.append({'name':'pytest','status':'skipped','reason':'explicit --skip-tests'})
        else:command('pytest',[sys.executable,'-m','pytest','-q','--junitxml='+str(output/'tests.xml')])
        if args.skip_dashboard:checks.append({'name':'dashboard','status':'skipped','reason':'explicit --skip-dashboard'})
        else:
            tick=time.perf_counter()
            try:
                result=dashboard_smoke(output);checks.append({'name':'dashboard','status':'passed','interactions':result['checks_count'],'seconds':time.perf_counter()-tick})
            except Exception as error:checks.append({'name':'dashboard','status':'failed','error':str(error),'seconds':time.perf_counter()-tick})
    except Exception as error:checks.append({'name':'runner','status':'failed','error':str(error)})
    unchanged=snapshot()==before
    checks.append({'name':'immutable_inputs','status':'passed' if unchanged else 'failed'})
    passed=all(c['status']=='passed' for c in checks)
    result={'status':'passed' if passed else 'incomplete_or_failed','python':sys.executable,'checks':checks,'seconds':time.perf_counter()-start,
            'output_dir':str(output.relative_to(ROOT)),'original_inputs_unchanged':unchanged,
            'reproduction':'Separate opt-in scripts/reproduce_isolated.py; not silently claimed by this runner',
            'official_test':'Fixed saved-order parity only; no new forecast/policy selection or new proposed orders'}
    (output/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'reports/qa/latest_checks.json').write_text(json.dumps({'path':str((output/'summary.json').relative_to(ROOT))},indent=2),encoding='utf-8')
    require(passed,'At least one QA stage failed or was skipped; see summary.json')


if __name__=='__main__':main()
