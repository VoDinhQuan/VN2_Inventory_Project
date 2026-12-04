"""Run unchanged legacy tests in a byte-exact, isolated research reference view.

Antigravity added design inputs to reference/ui. V1's frozen guard intentionally
inventories the whole reference tree; do not weaken it or rewrite its manifest.
This runner keeps the live tree intact and copies current application/tests plus
the original manifest's research references into an independent test workspace.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
DESIGNS = {'reference/ui/VN2_Intelligence_Preview (1).html', 'reference/ui/vn2_preview_check.png'}


def sha256(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle,'sha256').hexdigest()


def validate_references(root: Path, expected: dict[str,str]) -> dict[str,str]:
    """Accept only declared design additions; reject changed/missing research or other files."""
    actual = {p.relative_to(root).as_posix():sha256(p) for p in (root/'reference').rglob('*') if p.is_file()}
    changed = [p for p,h in expected.items() if actual.get(p)!=h]
    unexpected = set(actual)-set(expected)-DESIGNS
    if changed or unexpected:
        raise ValueError(f'Reference mismatch: changed={changed}, unexpected={sorted(unexpected)}')
    return {p:actual[p] for p in sorted(set(actual)&DESIGNS)}


def main() -> None:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--baseline',type=Path,required=True,help='Current protected assets inventory, including ignored model/results files')
    args=parser.parse_args()
    out=args.output.resolve()
    out.relative_to(ROOT/'reports')
    out.mkdir(parents=True,exist_ok=False)
    workspace=out/'workspace'
    workspace.mkdir()
    latest=json.loads((ROOT/'results/official_test/latest.json').read_text('utf-8'))
    manifest=json.loads((ROOT/'results/official_test'/latest['run_dir']/'manifest.json').read_text('utf-8'))
    designs=validate_references(ROOT,manifest['data_hashes'])
    protected=json.loads(args.baseline.read_text('utf-8'))
    paths=set(protected)
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf-8').split('\0')
    paths.update(p for p in tracked if p)
    # Include current uncommitted code/tests, not only the WIP Git tree.
    for folder in ['dashboard','tests','scripts','audit_tools']:
        paths.update(p.relative_to(ROOT).as_posix() for p in (ROOT/folder).rglob('*.py') if '__pycache__' not in p.parts)
    copied: dict[str,str]={}
    for relative in sorted(paths):
        if relative.startswith('reference/') and relative not in manifest['data_hashes']:
            if relative not in DESIGNS:
                raise ValueError('Undeclared reference exclusion: '+relative)
            continue
        source=(ROOT/relative).resolve()
        source.relative_to(ROOT)
        if out==source or out in source.parents:
            continue
        if not source.is_file():
            raise FileNotFoundError(source)
        target=workspace/relative
        target.resolve().relative_to(workspace)
        target.parent.mkdir(parents=True,exist_ok=True)
        digest=sha256(source)
        shutil.copy2(source,target)
        if sha256(target)!=digest:
            raise ValueError('Copy checksum mismatch: '+relative)
        copied[relative]=digest
    for relative,digest in manifest['data_hashes'].items():
        if copied.get(relative)!=digest:
            raise ValueError('Frozen reference not reproduced: '+relative)
    subprocess.run(['git','init','--quiet'],cwd=workspace,check=True,capture_output=True)
    subprocess.run(['git','-c','user.name=VN2 QA Snapshot','-c','user.email=qa@localhost',
                    'commit','--quiet','--allow-empty','-m','Isolated current-code QA snapshot'],
                   cwd=workspace,check=True,capture_output=True)
    environment=os.environ.copy()
    environment.pop('VN2_DATA_DIR',None)
    environment.pop('VN2_DB_PATH',None)
    environment['PYTHONPATH']=str(workspace)
    command=[sys.executable,'-X','utf8','-m','pytest','tests','audit_tools/phase13_1/tests',
             '--junitxml='+str(out/'tests.xml'),'-q']
    start=time.perf_counter()
    with (out/'tests.log').open('w',encoding='utf-8') as log:
        result=subprocess.run(command,cwd=workspace,env=environment,stdout=log,stderr=subprocess.STDOUT)
    unchanged=[p for p,h in copied.items() if sha256(ROOT/p)!=h]
    report={'exit_code':result.returncode,'command':command,'cwd':str(workspace),
            'seconds':time.perf_counter()-start,'reference_profile':'frozen research, current UI tested separately in live workspace',
            'frozen_references':manifest['data_hashes'],'design_assets_kept_in_live_workspace':designs,
            'copied_files':copied,'source_changed_during_run':unchanged,
            'note':'Independent file copies; no patched guard, fake checksum or rewritten frozen manifest. The original root-level full-suite failure is retained separately.'}
    (out/'execution.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Isolated pytest exit:',result.returncode,'seconds:',round(report['seconds'],2),'source changes:',unchanged)
    sys.exit(result.returncode or bool(unchanged))


if __name__=='__main__':
    main()
