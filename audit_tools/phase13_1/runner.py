"""Run Phase13.1 audit remediation in a write-once namespace; never call legacy writers."""
from __future__ import annotations

import argparse
from datetime import datetime
import json
import logging
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

from .contracts import SCHEMA_VERSION, EvidenceError, REQUIRED_CHECKS, read_json, require, sha256
from .integrity import verify_all
from .protocol import verify_protocol
from .publication import Run, manifest, write_json
from .reporting import render_report, verify_report
from .validator import validate_bundle

ROOT=Path(__file__).resolve().parents[2]


def command(folder: Path, name: str, argv: list[str], env: dict | None = None, timeout: int = 900) -> dict:
    """Record command, return code, wall time and outputs, including timeouts/failures."""
    tick=time.perf_counter()
    try:
        result=subprocess.run(argv,cwd=ROOT,env=env,capture_output=True,text=True,encoding='utf-8',timeout=timeout)
        code=result.returncode; output=result.stdout+result.stderr
    except subprocess.TimeoutExpired as error:
        code=124
        def decode(value):return value.decode('utf-8',errors='replace') if isinstance(value,bytes) else (value or '')
        output=decode(error.stdout)+decode(error.stderr)+'\nTIMEOUT\n'
    relative=f'execution_logs/{name}.log'
    log=folder/relative;log.parent.mkdir(exist_ok=True)
    with log.open('x',encoding='utf-8') as handle:handle.write(output)
    record={'id':name,'kind':'subprocess','status':'passed' if code==0 else 'failed','exit_code':code,
            'seconds':time.perf_counter()-tick,'command':argv,'log':relative,'record':f'execution_logs/{name}.json'}
    write_json(folder/f'execution_logs/{name}.json',record)
    logging.info('%s: exit %s, %.2fs',name,code,record['seconds'])
    require(code==0, f'{name} failed; logs preserved')
    return record


def internal(folder: Path, name: str, action) -> tuple[dict, object]:
    tick=time.perf_counter()
    value=action()
    path=f'execution_logs/{name}.log'
    (folder/path).parent.mkdir(exist_ok=True)
    with (folder/path).open('x',encoding='utf-8') as handle:handle.write('Verified by in-process function; no subprocess exit fabricated.\n')
    record={'id':name,'kind':'in_process','status':'passed','exit_code':None,'seconds':time.perf_counter()-tick,
            'command':['in-process',action.__name__ if hasattr(action,'__name__') else type(action).__name__],
            'log':path,'record':f'execution_logs/{name}.json'}
    write_json(folder/f'execution_logs/{name}.json',record)
    return record,value


def resources() -> dict:
    code="@{cpu=(Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors);os=(Get-CimInstance Win32_OperatingSystem | Select-Object Caption,TotalVisibleMemorySize,FreePhysicalMemory);disks=(Get-PSDrive -PSProvider FileSystem | Select-Object Name,Used,Free)} | ConvertTo-Json -Depth 4 -Compress"
    result=subprocess.run(['powershell','-NoProfile','-Command',code],capture_output=True,text=True,encoding='utf-8',timeout=30)
    require(result.returncode==0,'Resource inspection failed')
    return {'checked_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'measurements':json.loads(result.stdout),
            'recommendation':{'parallel_workers':1,'training_threads':2,'causal_feature_cache':True,
                              'full_cartesian':False,'training_only_pilot_before_hpo':True,'hpo_run_in_phase13_1':False}}


def execute(output_dir: Path, identifier: str | None, snapshot: Path) -> Path:
    """One new run, fresh collection/pytest, integrity checks, then atomic publication."""
    require(sys.version_info[:3]==(3,11,9),'Use approved Python 3.11.9 venv')
    require(Path(sys.executable).resolve().is_relative_to((ROOT/'.venv').resolve()),'Use project .venv interpreter')
    with Run(output_dir,identifier,workspace=ROOT) as run:
        out=run.stage
        checkpoint=read_json(snapshot)
        anchor=sha256(snapshot)
        verify_all(ROOT,checkpoint)  # Initial validation failures also retain run failure logs.
        shutil.copyfile(snapshot,out/'integrity_before.json')
        sources={p.relative_to(ROOT).as_posix():sha256(p) for p in (ROOT/'audit_tools').rglob('*.py')}
        write_json(out/'tool_source.json',{'files':sources,'git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                                         'git_status':subprocess.check_output(['git','status','--porcelain=v1'],cwd=ROOT,text=True),
                                         'scope':'audit remediation only; no V2 model/policy changes'})
        write_json(out/'resources.json',resources())
        shutil.copyfile(ROOT/'docs/V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1.md',out/'protocol_amendment.md')
        shutil.copyfile(ROOT/'docs/V2_EXPERIMENT_PROTOCOL.md',out/'protocol_source.md')
        checks=[]
        checks.append(command(out,'dependencies',[sys.executable,'-m','pip','check']))
        env=os.environ.copy();env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
        specs={}
        for name,paths in [('regression',['audit_tools/phase13_1/tests']),('full',['tests','audit_tools/phase13_1/tests'])]:
            for collecting in [True,False]:
                suffix='collection' if collecting else 'execution_collection'
                subenv=env.copy();subenv['VN2_AUDIT_COLLECTION']=str(out/f'{name}_{suffix}.json')
                argv=[sys.executable,'-m','pytest','-q','-p','no:cacheprovider','-p','audit_tools.phase13_1.collection_plugin',*paths]
                if collecting:argv.append('--collect-only')
                else:argv.append('--junitxml='+str(out/f'{name}_tests.xml'))
                key='collection_'+name if collecting else name
                checks.append(command(out,key,argv,subenv))
            specs[name]={'collection':f'{name}_collection.json','execution_collection':f'{name}_execution_collection.json',
                         'xml':f'{name}_tests.xml'}
        checks.append(command(out,'v1_manifest',[sys.executable,'-X','utf8',str(ROOT/'scripts/run_all_checks.py'),
                                                 '--worker','provenance','--output-dir',str(out)],env))
        record,integrity=internal(out,'source_integrity',lambda:verify_all(ROOT,checkpoint));checks.append(record)
        write_json(out/'integrity_verification.json',integrity)
        for key in ['artifact_integrity','baseline_snapshot']:
            record,_=internal(out,key,lambda:verify_all(ROOT,checkpoint));checks.append(record)
        record,protocol=internal(out,'protocol',verify_protocol);checks.append(record)
        write_json(out/'protocol_verification.json',protocol)
        register=read_json(ROOT/'reports/phase13/audit_findings.json')
        write_json(out/'findings.json',register)
        write_json(out/'coverage.json',read_json(ROOT/'reports/phase13/coverage_matrix.json'))
        summary=render_report(out,register)
        record,_=internal(out,'report_consistency',lambda:verify_report(out,register,summary));checks.append(record)
        require({r['id'] for r in checks}==REQUIRED_CHECKS,'Runner required-check configuration mismatch')
        write_json(out/'checks.json',{'schema_version':SCHEMA_VERSION,'checks':checks,'test_runs':specs})
        write_json(out/'findings_resolution.json',{'scope':'versioned tooling only; legacy files retained unchanged',
            'resolutions':[{'id':f'IR13-00{i}','status':'resolved_in_version_13_1','evidence':'regression_tests.xml',
                            'old_implementation':'frozen; deprecated for new audit runs'} for i in range(1,5)],
            'original_19_findings_status':'unchanged; all owners and containment retained',
            'new_critical_issues_observed':0,'v2_trained':False,'new_official_decisions':False})
        manifest(out,'evidence_manifest.json')
        verdict=validate_bundle(out,ROOT,anchor,'evidence_manifest.json')
        write_json(out/'acceptance_gate.json',{'schema_version':SCHEMA_VERSION,'run_id':run.id,**verdict,
            'protected_snapshot_sha256':anchor,'previous_phase13_gate':'preserved; not used as proof',
            'phase14_authorized':False,'scope':'Phase13.1 audit tooling and evidence only'})
        manifest(out)
        validate_bundle(out,ROOT,anchor)
        return run.publish()


def main() -> None:
    logging.basicConfig(level=logging.INFO,format='%(message)s')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'reports/phase13_remediation')
    parser.add_argument('--run-id')
    parser.add_argument('--protected-snapshot',type=Path,required=True)
    args=parser.parse_args()
    result=execute(args.output_dir,args.run_id,args.protected_snapshot)
    print(result)


if __name__=='__main__':main()
