"""Seal new release inventories only, refusing to overwrite existing evidence."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PAPER = ROOT / 'reports/thesis_release/20261204'


def sha(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open('x', encoding='utf-8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)


def main() -> None:
    previous = json.loads((ROOT / 'reports/antigravity_redesign/takeover_20261204/artifact_manifest.json').read_text('utf-8'))
    evidence_changes = [p for p, metadata in previous['evidence'].items()
                        if not (ROOT / p).is_file() or sha(ROOT / p) != metadata['sha256']]
    allowed_docs = {'README.md', 'HANDOVER.md', 'PROJECT_STATUS.md', 'CHANGELOG.md'}
    unexpected_changes = [p for p, h in previous['source_and_docs'].items()
                          if p not in allowed_docs and (not (ROOT / p).is_file() or sha(ROOT / p) != h)]
    save('prior_manifest_verification.json', {'evidence_files': len(previous['evidence']),
        'evidence_changes': evidence_changes, 'unexpected_source_changes': unexpected_changes,
        'declared_updated_docs': sorted(allowed_docs)})
    assert not evidence_changes and not unexpected_changes
    # Keep the full registry and byte-exact reference inventory. No restricted
    # assets are copied or archived by this tool; this is a file list only.
    initial = json.loads((OUT / 'offline_files.initial.json').read_text('utf-8'))
    paths = {r['path'] for r in initial['files']}
    paths |= allowed_docs | {'AGENTS.md', 'scripts/verify_offline_release.py'}
    paths |= {p.relative_to(ROOT).as_posix() for p in (ROOT / 'docs/release').glob('*.md')}
    paths |= {p.relative_to(ROOT).as_posix() for p in PAPER.rglob('*') if p.is_file()}
    paths |= {(OUT / name).relative_to(ROOT).as_posix()
              for name in ['QA_REPORT.md', 'RELEASE_REPORT.md', 'REDISTRIBUTION_REVIEW.md']}
    records = []
    initial_roles = {r['path']: r['role'] for r in initial['files']}
    for relative in sorted(paths):
        path = ROOT / relative
        records.append({'path': relative, 'bytes': path.stat().st_size, 'sha256': sha(path),
            'role': initial_roles.get(relative, 'release_document_or_verifier'),
            'redistribution': 'review_before_external_distribution'})
    manifest = {'schema_version': 1, 'profile': 'complete_demo_with_registry',
        'application_baseline': 'b3712b1c', 'release_date': '2026-12-05',
        'count': len(records), 'bytes': sum(r['bytes'] for r in records), 'files': records,
        'note': 'Inventory, not a public bundle/license; deliver this manifest separately. Keep relative paths and byte-exact copies. Excludes cache, Git, venv, QA copies and raw browser traces.'}
    save('offline_files.json', manifest)
    with (OUT / 'offline_files.csv').open('x', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    command = [sys.executable, '-X', 'utf8', str(ROOT / 'scripts/verify_offline_release.py'),
               '--manifest', str(OUT / 'offline_files.json'), '--output', str(OUT / 'offline_verification.json')]
    with (OUT / 'offline_verification.log').open('x', encoding='utf-8') as handle:
        checked = subprocess.run(command, cwd=ROOT, stdout=handle, stderr=subprocess.STDOUT, check=False)
    save('offline_execution.json', {'command': command, 'exit_code': checked.returncode})
    if checked.returncode:
        raise ValueError('Offline inventory verification failed')
    checked = subprocess.run([sys.executable, '-X', 'utf8', str(OUT / 'collect_evidence.py'), '--final'],
                             cwd=ROOT, check=False, capture_output=True, text=True)
    save('preservation_execution.json', {'exit_code': checked.returncode,
        'stdout': checked.stdout, 'stderr': checked.stderr})
    if checked.returncode:
        raise ValueError('Preservation verification failed')
    evidence = {p.relative_to(ROOT).as_posix(): sha(p) for p in OUT.rglob('*')
                if p.is_file() and p.suffix != '.zip' and '__pycache__' not in p.parts
                and '.pytest_cache' not in p.parts and p.name != 'release_manifest.json'}
    source_docs = {r['path']: r['sha256'] for r in records
                   if not r['path'].startswith(('models/', 'results/', 'data/', 'reference/'))
                   and r['path'] != 'database/vn2.sqlite3'}
    save('release_manifest.json', {'schema_version': 1,
        'run_id': OUT.name, 'application_baseline': 'b3712b1c',
        'branch': subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT).decode().strip(),
        'v1_freeze_tag': subprocess.check_output(['git', 'rev-parse', 'v1-freeze-20261201'], cwd=ROOT).decode().strip(),
        'source_and_docs': source_docs, 'evidence': evidence,
        'offline_inventory_sha256': sha(OUT / 'offline_files.json'),
        'excluded': 'Manifest self; raw ZIP traces local-only; caches; no copied QA workspaces.',
        'research_changes': [], 'new_official_test_runs': 0, 'findings_closed': []})
    print('Release inventory:', len(records), 'files;', manifest['bytes'], 'bytes')
    print('Release manifest SHA-256:', sha(OUT / 'release_manifest.json'))


if __name__ == '__main__':
    main()
