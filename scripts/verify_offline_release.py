"""Verify a handed-over VN2 file inventory without importing or changing research."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from typing import Any


def verify(root: Path, manifest: dict[str, Any]) -> dict[str, Any]:
    """Fail closed on malformed inventories, unsafe paths or changed/missing files."""
    root = root.resolve(strict=True)
    if manifest.get('schema_version') != 1:
        raise ValueError('Unsupported inventory schema')
    records = manifest.get('files')
    if not isinstance(records, list) or not records:
        raise ValueError('Empty/invalid file inventory')
    seen: set[str] = set()
    total = 0
    for record in records:
        relative = record['path']
        if not isinstance(relative, str) or '\\' in relative:
            raise ValueError('Expected canonical relative path')
        path = Path(relative)
        if path.is_absolute() or '..' in path.parts or path.as_posix() != relative:
            raise ValueError('Unsafe/noncanonical path: ' + relative)
        if relative.casefold() in seen:
            raise ValueError('Duplicate path: ' + relative)
        seen.add(relative.casefold())
        target = (root / path).resolve(strict=True)
        target.relative_to(root)
        expected_size = record['bytes']
        expected_hash = record['sha256']
        if type(expected_size) is not int or expected_size < 0:
            raise ValueError('Invalid file size')
        if not isinstance(expected_hash, str) or len(expected_hash) != 64 or any(
            c not in '0123456789abcdef' for c in expected_hash
        ):
            raise ValueError('Invalid SHA-256')
        with target.open('rb') as handle:
            actual = hashlib.file_digest(handle, 'sha256').hexdigest()
        if target.stat().st_size != expected_size or actual != expected_hash:
            raise ValueError('File mismatch: ' + relative)
        total += expected_size
    if manifest.get('count') != len(records) or manifest.get('bytes') != total:
        raise ValueError('Inventory totals mismatch')
    result: dict[str, Any] = {'status': 'passed', 'files': len(records), 'bytes': total}
    if 'database/vn2.sqlite3' in seen:
        # Read-only SQLite access; never import/rebuild the database for a demo.
        uri = (root / 'database/vn2.sqlite3').as_uri() + '?mode=ro'
        with sqlite3.connect(uri, uri=True) as connection:
            integrity = connection.execute('PRAGMA integrity_check').fetchall()
            violations = connection.execute('PRAGMA foreign_key_check').fetchall()
        if integrity != [('ok',)] or violations:
            raise ValueError('SQLite integrity/foreign-key check failed')
        result['database_integrity'] = 'ok'
        result['foreign_key_violations'] = len(violations)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--manifest', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text('utf-8'))
        if not isinstance(manifest, dict):
            raise ValueError('Expected JSON object')
        result = verify(args.root, manifest)
    except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
        result = {'status': 'failed', 'error': str(error)}
    if args.output:
        with args.output.open('x', encoding='utf-8') as handle:
            json.dump(result, handle, ensure_ascii=False, indent=2)
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
