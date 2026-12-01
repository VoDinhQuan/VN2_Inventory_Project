"""Sandbox-only report regeneration and Git inventory negative controls."""
from contextlib import redirect_stdout
from io import StringIO
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent


def main() -> None:
    destination = OUT/'helper_probes.json'
    if destination.exists():
        raise FileExistsError(destination)
    spec = importlib.util.spec_from_file_location('review_report_builder', ROOT/'reports/phase13/build_audit_report.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix='vn2_review_helpers_') as folder:
        sandbox = Path(folder)
        target = sandbox/'reports/phase13'
        target.mkdir(parents=True)
        (sandbox/'docs').mkdir()
        inputs = ['checks/summary.json','audit_findings.json','baseline_snapshot.json','contract_probes.json',
                  'data_audit/summary.json','checks/research.json','checks/database.json','checks/agent_smoke.json',
                  'checks/tests.xml','checks/pytest.log']
        for name in inputs:
            (target/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/'reports/phase13'/name,target/name)
        source = Path('results/official_test/20261127T195727_7863611b/comparison.csv')
        (sandbox/source).parent.mkdir(parents=True)
        shutil.copyfile(ROOT/source,sandbox/source)
        audit = json.loads((target/'audit_findings.json').read_text(encoding='utf-8'))
        next(f for f in audit['findings'] if f['severity']=='High')['severity']='Medium'
        audit['severity_counts']['High'] -= 1
        audit['severity_counts']['Medium'] += 1
        (target/'audit_findings.json').write_text(json.dumps(audit),encoding='utf-8')
        module.ROOT=sandbox
        module.OUT=target
        with redirect_stdout(StringIO()): module.main()
        header = next(line for line in (sandbox/'docs/PHASE13_AUDIT.md').read_text(encoding='utf-8').splitlines() if 'findings:' in line)
        (target/'verification_summary.json').write_text('review sentinel',encoding='utf-8')
        with redirect_stdout(StringIO()): module.main()
        result = {'sandbox_input_counts':audit['severity_counts'], 'generated_header':header,
                  'existing_report_overwritten_without_refusal':(target/'verification_summary.json').read_text(encoding='utf-8')!='review sentinel'}
    with tempfile.TemporaryDirectory(prefix='vn2_review_git_') as folder:
        repo=Path(folder)
        def git(*args):
            return subprocess.check_output(['git','-c','gc.auto=0',*args],cwd=repo,text=True,stderr=subprocess.STDOUT).strip()
        git('init','-q')
        (repo/'src').mkdir()
        (repo/'src/base.py').write_text('base = 1\n',encoding='utf-8')
        git('add','src/base.py')
        git('-c','user.name=Review Sandbox','-c','user.email=review@vn2.local','commit','-qm','temporary fixture')
        git('tag','v1-freeze-20261201')
        (repo/'src/untracked_algorithm.py').write_text('new_algorithm = True\n',encoding='utf-8')
        result['untracked_git_control']={'gate_diff_output':git('diff','v1-freeze-20261201','--name-only','--','src'),
                                         'actual_status':git('status','--short','--untracked-files=all')}
    destination.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
