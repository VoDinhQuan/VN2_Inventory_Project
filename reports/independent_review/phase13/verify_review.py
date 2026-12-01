"""Independent Phase13 checks; output isolated, gate negative controls use temporary metadata."""
from __future__ import annotations

import ast
from collections import Counter
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
import zipfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
P13 = ROOT / 'reports/phase13'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(P13))


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(2**20), b''):
            h.update(chunk)
    return h.hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def main() -> None:
    if (OUT / 'evidence.json').exists():
        raise FileExistsError('Review evidence is write-once; choose a new review directory.')
    start = time.perf_counter()
    baseline = load(P13 / 'baseline_snapshot.json')
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    paths = set(baseline['files']) | {p for p in tracked if p}
    before = {p: sha(ROOT / p) for p in paths}
    report = {'reviewed_commit': subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
              'started_at': datetime.now(ZoneInfo('Asia/Saigon')).isoformat(), 'python': sys.version}
    manifest = load(P13 / 'artifact_manifest.json')
    report['manifest_file_mismatches'] = [p for p,v in manifest['files'].items() if sha(ROOT / p) != v['sha256']]
    report['manifest_document_mismatches'] = [p for p,v in manifest['documents'].items() if sha(ROOT / p) != v]
    report['manifest_counts'] = {'files': len(manifest['files']), 'documents': len(manifest['documents'])}
    report['baseline_changed'] = [p for p,v in baseline['files'].items() if before[p] != v['sha256']]
    backup = ROOT / baseline['backup']['path']
    report['zip_sha_matches'] = sha(backup) == baseline['backup']['sha256']
    with zipfile.ZipFile(backup) as archive:
        members = set(archive.namelist())
        bad = []
        for p,v in baseline['files'].items():
            h = hashlib.sha256()
            with archive.open(p) as member:
                for chunk in iter(lambda: member.read(2**20), b''):
                    h.update(chunk)
            if h.hexdigest() != v['sha256']: bad.append(p)
        report['zip_members'] = {'count':len(members), 'missing': sorted(set(baseline['files'])-members),
                                 'extra':sorted(members-set(baseline['files'])), 'hash_mismatches':bad}
    suite = ET.parse(P13 / 'checks/tests.xml').getroot()
    cases = suite.findall('.//testcase')
    report['original_xml'] = {'cases':len(cases), 'failures':len(suite.findall('.//failure')),
                              'errors':len(suite.findall('.//error')), 'skipped':len(suite.findall('.//skipped')),
                              'unique_cases':len({(c.get('classname'),c.get('name')) for c in cases})}
    findings = load(P13 / 'audit_findings.json')['findings']
    report['finding_counts'] = dict(Counter(f['severity'] for f in findings))
    report['source_anchor_mismatches'] = [f['id'] for f in findings if sha(ROOT/f['file']) != f['source_location']['sha256'] or
        (ROOT/f['file']).read_text(encoding='utf-8-sig').splitlines()[f['source_location']['line']-1].strip() != f['source_location']['snippet']]
    changed = subprocess.check_output(['git','diff','v1-freeze-20261201','HEAD','--name-only'],cwd=ROOT,text=True).splitlines()
    report['diff'] = changed
    report['new_python_parse'] = []
    for p in changed:
        if p.endswith('.py'):
            ast.parse((ROOT/p).read_text(encoding='utf-8'))
            report['new_python_parse'].append(p)
    # Exercise the actual gate main, redirecting ONLY its output/input metadata to temp.
    spec = importlib.util.spec_from_file_location('phase13_gate_review', P13/'finalize_gate.py')
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    controls = []
    for name in ['unaltered_control', 'zero_tests_no_subchecks', 'empty_findings_and_coverage', 'corrupt_test_xml']:
        with tempfile.TemporaryDirectory(prefix='vn2_independent_gate_') as folder:
            temp = Path(folder)
            (temp/'checks').mkdir()
            for p in ['baseline_snapshot.json','audit_findings.json','verification_summary.json','coverage_matrix.json','baseline_config_addendum.json']:
                (temp/p).write_bytes((P13/p).read_bytes())
            (temp/'checks/summary.json').write_bytes((P13/'checks/summary.json').read_bytes())
            (temp/'v1_streamlit_config.toml').write_bytes((P13/'v1_streamlit_config.toml').read_bytes())
            if name == 'zero_tests_no_subchecks':
                (temp/'checks/summary.json').write_text(json.dumps({'status':'passed','checks':[]}),encoding='utf-8')
                s = load(temp/'verification_summary.json')
                s['pytest'] = dict(tests=0, failures=0, errors=0, skipped=0)
                (temp/'verification_summary.json').write_text(json.dumps(s),encoding='utf-8')
            if name == 'empty_findings_and_coverage':
                f = load(temp/'audit_findings.json'); f['findings'] = []
                (temp/'audit_findings.json').write_text(json.dumps(f),encoding='utf-8')
                (temp/'coverage_matrix.json').write_text(json.dumps([{}]*25),encoding='utf-8')
            if name == 'corrupt_test_xml':
                (temp/'checks/tests.xml').write_text('not XML',encoding='utf-8')
            gate.OUT = temp
            gate.main()
            controls.append({'case':name, 'actual':load(temp/'acceptance_gate.json')['phase13_audit_gate'],
                             'expected':'PASS' if name == 'unaltered_control' else 'REJECT'})
    report['gate_negative_controls'] = controls
    # Fresh independent arithmetic on historical data, never Official selection.
    from src.data_loader import VN2DataLoader
    history = VN2DataLoader().load_history().long
    report['history'] = {'rows':len(history), 'pairs':len(history[['Store','Product']].drop_duplicates()),
                         'weeks':history.date.nunique(), 'zeros':int(history.sales.eq(0).sum()),
                         'missing_sales':int(history.sales.isna().sum()),
                         'false_flags':int(history.in_stock.eq(False).sum()),
                         'zero_true':int((history.sales.eq(0)&history.in_stock.eq(True)).sum())}
    import pandas as pd
    comparison = pd.read_csv(ROOT/'results/official_test/20261127T195727_7863611b/comparison.csv')
    saved = pd.read_csv(P13/'v1_verified_scores.csv')
    merged = saved.merge(comparison, on='experiment', suffixes=('_audit','_source'), validate='one_to_one')
    report['scores_source_max_difference'] = float(max((merged[c+'_audit']-merged[c+'_source']).abs().max() for c in ['score','fill_rate','holding_cost','shortage_cost']))
    report['score_cost_sum_max_difference'] = float((comparison.score-comparison.holding_cost-comparison.shortage_cost).abs().max())
    commands = [('pytest',[sys.executable,'-m','pytest','-q','-p','no:cacheprovider','--junitxml='+str(OUT/'tests.xml')])]
    for name in ['provenance','research','parity']:
        commands.append((name,[sys.executable,'-X','utf8',str(ROOT/'scripts/run_all_checks.py'),'--worker',name,'--output-dir',str(OUT)]))
    report['fresh_commands'] = []
    for name,cmd in commands:
        tick = time.perf_counter()
        result = subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True,encoding='utf-8',timeout=900)
        (OUT/(name+'.log')).write_text(result.stdout+result.stderr,encoding='utf-8')
        report['fresh_commands'].append({'name':name,'command':cmd,'exit_code':result.returncode,'seconds':time.perf_counter()-tick})
    report['changed_after_checks'] = [p for p,v in before.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=v]
    report['seconds'] = time.perf_counter()-start
    (OUT/'evidence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    main()
