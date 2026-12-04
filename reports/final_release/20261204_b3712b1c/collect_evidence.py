"""Read-only release inventory and reconciliation; never train, import or replay."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PREVIOUS = ROOT / 'reports/antigravity_redesign/takeover_20261204'
MUTABLE = {'README.md', 'PROJECT_STATUS.md', 'CHANGELOG.md', 'HANDOVER.md'}


def digest(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)


def load(path: Path) -> dict:
    return json.loads(path.read_text('utf-8'))


def tracked() -> list[str]:
    raw = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT)
    return [p for p in raw.decode('utf-8').split('\0') if p]


def xml_counts(path: Path) -> dict:
    tree = ET.parse(path)
    cases = tree.findall('.//testcase')
    ids = [(c.attrib['classname'], c.attrib['name']) for c in cases]
    assert cases and len(set(ids)) == len(ids), 'Empty/duplicate XML tests'
    counts = {key: sum(c.find(key) is not None for c in cases)
              for key in ['failure', 'error', 'skipped']}
    suites = tree.findall('.//testsuite')
    assert sum(int(s.attrib['tests']) for s in suites) == len(cases)
    for singular, plural in [('failure', 'failures'), ('error', 'errors'), ('skipped', 'skipped')]:
        assert counts[singular] == sum(int(s.attrib[plural]) for s in suites)
    return {'cases': len(cases), **counts, 'passed': len(cases) - sum(counts.values()),
            'ids': ids, 'sha256': digest(path)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--final', action='store_true')
    args = parser.parse_args()
    if args.final:
        baseline = load(OUT / 'preservation_before.json')
        changed = [p for p, h in baseline.items() if not (ROOT / p).is_file() or digest(ROOT / p) != h]
        save('preservation_after.json', {'files': len(baseline), 'changed': changed,
             'database_sha256': digest(ROOT / 'database/vn2.sqlite3')})
        if changed:
            raise ValueError(changed)
        print('Preservation verified:', len(baseline), 'files')
        return

    old = load(PREVIOUS / 'protected_before.json')
    assert old and all((ROOT / p).is_file() and digest(ROOT / p) == h for p, h in old.items())
    preserve = set(old) | (set(tracked()) - MUTABLE)
    save('preservation_before.json', {p: digest(ROOT / p) for p in sorted(preserve)})
    save('git_before.json', {label: subprocess.check_output(command, cwd=ROOT).decode('utf-8').strip()
         for label, command in {
             'head': ['git', 'rev-parse', 'HEAD'], 'branch': ['git', 'branch', '--show-current'],
             'freeze_tag': ['git', 'rev-parse', 'v1-freeze-20261201'],
             'status': ['git', 'status', '--short']}.items()})
    snapshot = xml_counts(PREVIOUS / 'frozen_reference_final/tests.xml')
    collection = load(PREVIOUS / 'collection.json')
    collected = {(n.split('::', 1)[0][:-3].replace('/', '.'), n.split('::', 1)[1])
                 for n in collection['nodeids']}
    assert len(collected) == len(collection['nodeids'])
    assert collected == {tuple(n) for n in snapshot['ids']}
    execution = load(PREVIOUS / 'frozen_reference_final/execution.json')
    assert execution['exit_code'] == 0 and not execution['source_changed_during_run']
    executable_changes = [p for p, h in execution['copied_files'].items()
                          if (p.endswith(('.py', '.yaml', '.toml', '.css', '.svg', '.sql'))
                              and (not (ROOT / p).is_file() or digest(ROOT / p) != h))]
    assert not executable_changes, executable_changes
    save('test_evidence_reconciliation.json', {
        'snapshot': snapshot, 'collection_matches': True, 'snapshot_exit_code': execution['exit_code'],
        'executable_changes_since_snapshot': executable_changes,
        'root': xml_counts(PREVIOUS / 'full_tests.xml'),
        'note': 'Existing execution evidence verified; not a new full-suite execution.'})

    db = ROOT / 'database/vn2.sqlite3'
    with sqlite3.connect(db.as_uri() + '?mode=ro', uri=True) as connection:
        connection.row_factory = sqlite3.Row
        rows = lambda sql: [dict(r) for r in connection.execute(sql)]
        registered = rows('SELECT relative_path,sha256,kind FROM Artifacts ORDER BY relative_path')
        mismatches = [r['relative_path'] for r in registered
                      if not (ROOT / r['relative_path']).is_file()
                      or digest(ROOT / r['relative_path']) != r['sha256']]
        assert registered and not mismatches, mismatches
        integrity = rows('PRAGMA integrity_check')
        foreign_keys = rows('PRAGMA foreign_key_check')
        assert integrity == [{'integrity_check': 'ok'}] and not foreign_keys
        tables = [r['name'] for r in rows("SELECT name FROM sqlite_master WHERE type='table'")]
        save('database_checks.json', {'sha256': digest(db), 'bytes': db.stat().st_size,
             'integrity_check': integrity, 'foreign_key_check': foreign_keys,
             'registered_artifacts': len(registered), 'artifact_hash_mismatches': mismatches,
             'row_counts': {table: connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
                            for table in tables}})
        sales = rows("SELECT COUNT(*) observations,COUNT(DISTINCT week_start) weeks,SUM(units) units,"
                     "SUM(units=0) zero_sales,MIN(week_start) first,MAX(week_start) last "
                     "FROM WeeklySales WHERE split='historical'")
        save('historical_summary.json', sales)

    # A lean demo keeps the entire DB artifact registry so the UI checksum action
    # does not silently lose evidence. Include all original references for existing
    # frozen manifests; keep UI additions separate in the acceptance profile only.
    assets = {r['relative_path'] for r in registered}
    assets |= {p.relative_to(ROOT).as_posix() for p in (ROOT / 'reference').rglob('*') if p.is_file()}
    assets |= {p for p in tracked() if p.split('/')[0] in {'src', 'dashboard', 'scripts', 'configs', '.streamlit'}}
    assets |= {'database/vn2.sqlite3', 'database/schema.sql', 'results/official_test/latest.json',
               'docs/RETAIL_REDESIGN_GUIDE.md', 'docs/PHASE8_PROTOCOL.md', 'README.md', 'run_dashboard.bat'}
    assets |= {p.name for p in ROOT.glob('requirements*.txt')}
    assets = {p for p in assets if not p.endswith('.pyc') and p != '.streamlit/secrets.toml'}
    inventory = []
    kinds = {r['relative_path']: r['kind'] for r in registered}
    for relative in sorted(assets):
        path = ROOT / relative
        if not path.is_file():
            raise FileNotFoundError(path)
        inventory.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': digest(path),
                          'role': kinds.get(relative, 'application_or_provenance'),
                          'redistribution': 'review_before_external_distribution'})
    save('offline_files.initial.json', {'profile': 'complete_demo_with_registry', 'files': inventory,
         'count': len(inventory), 'bytes': sum(r['bytes'] for r in inventory),
         'note': 'Inventory only, not a public redistribution license; no raw data/PDF packaged.'})
    with (OUT / 'offline_files.initial.csv').open('x', newline='', encoding='utf-8-sig') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(inventory[0]))
        writer.writeheader()
        writer.writerows(inventory)
    excluded_names = {'.git', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache',
                      '.ruff_cache', 'workspace', 'clean_env', 'wheelhouse'}
    folders: dict[str, dict[str, int]] = {}
    pruned = []
    for current, directories, files in os.walk(ROOT):
        for name in directories[:]:
            path = Path(current) / name
            if name in excluded_names or path == ROOT / 'reports/qa/work':
                directories.remove(name)
                pruned.append(path.relative_to(ROOT).as_posix())
        for name in files:
            path = Path(current) / name
            key = path.relative_to(ROOT).parts[0]
            summary = folders.setdefault(key, {'files': 0, 'bytes': 0})
            summary['files'] += 1
            summary['bytes'] += path.stat().st_size
    save('folder_sizes.json', {'included': folders, 'pruned': pruned,
         'note': 'Logical file bytes, not disk allocation; excluded cache/environment/QA copies are not included.'})
    print('Inventory:', len(inventory), 'files;', sum(r['bytes'] for r in inventory), 'bytes')


if __name__ == '__main__':
    main()
