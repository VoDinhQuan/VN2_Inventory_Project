"""CLI regression checks in temporary sandboxes; no V1 files are changed."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

SCRIPT = Path(__file__).resolve().parents[3] / 'scripts/verify_offline_release.py'


@pytest.mark.parametrize('case', ['valid', 'empty', 'missing', 'modified', 'duplicate', 'traversal', 'totals'])
def test_real_cli_fail_closed(tmp_path: Path, case: str) -> None:
    root = tmp_path / 'bundle'
    root.mkdir()
    artifact = root / 'artifact.txt'
    artifact.write_bytes(b'known release bytes')
    record = {'path': artifact.name, 'bytes': artifact.stat().st_size,
              'sha256': hashlib.sha256(artifact.read_bytes()).hexdigest()}
    records = [record]
    if case == 'empty':
        records = []
    elif case == 'missing':
        artifact.unlink()
    elif case == 'modified':
        artifact.write_bytes(b'changed release data')
    elif case == 'duplicate':
        records = [record, record]
    elif case == 'traversal':
        record['path'] = '../artifact.txt'
    manifest = tmp_path / 'manifest.json'
    manifest.write_text(json.dumps({'schema_version': 1, 'files': records,
        'count': len(records), 'bytes': sum(r['bytes'] for r in records) + (1 if case == 'totals' else 0)}), encoding='utf-8')
    completed = subprocess.run([sys.executable, str(SCRIPT), '--root', str(root),
                               '--manifest', str(manifest)], capture_output=True, text=True, check=False)
    result = json.loads(completed.stdout)
    assert completed.returncode == (0 if case == 'valid' else 1), completed.stderr
    assert result['status'] == ('passed' if case == 'valid' else 'failed')
