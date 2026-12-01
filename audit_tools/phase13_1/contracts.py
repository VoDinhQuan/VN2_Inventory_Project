"""Strict evidence primitives; errors fail closed even under python -O."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
from typing import Any

SCHEMA_VERSION = '13.1.1'
SEVERITIES = ('Critical', 'High', 'Medium', 'Low')
COVERAGE = (
    'Data Integrity', 'Data Leakage', 'Temporal Validation', 'Target Alignment',
    'Missing Values', 'Stockout Censoring', 'Feature Engineering', 'Model Training',
    'Hyperparameter Optimization', 'Forecast Evaluation', 'Inventory Simulator',
    'Lead Time', 'Inventory Policies', 'Official Benchmark', 'Official Test',
    'Experiment Tracking', 'Reproducibility', 'Database Integrity', 'Dashboard',
    'Security', 'Software Architecture', 'Code Maintainability',
    'Unit and Integration Testing', 'Research Methodology', 'Thesis and Defense',
)
REQUIRED_CHECKS = frozenset({
    'dependencies', 'collection_regression', 'regression', 'collection_full', 'full',
    'source_integrity', 'artifact_integrity', 'baseline_snapshot', 'v1_manifest',
    'protocol', 'report_consistency',
})
SUBPROCESS_CHECKS = frozenset({'dependencies','collection_regression','regression','collection_full','full','v1_manifest'})


class EvidenceError(ValueError):
    """Evidence missing, invalid, inconsistent or unsupported."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvidenceError(message)


def sha256(path: Path) -> str:
    """Hash file bytes without allocating whole model/database files."""
    h = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(2**20), b''):
            h.update(chunk)
    return h.hexdigest()


def _pairs(pairs: list[tuple[str, Any]]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path: Path) -> Any:
    """Reject duplicate keys, NaN and Infinity in evidence JSON."""
    def invalid(value: str):
        raise EvidenceError(f'Non-finite JSON constant: {value}')
    try:
        return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_pairs, parse_constant=invalid)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise EvidenceError(f'Cannot read JSON {path.name}: {error}') from error


def obj(value: Any, fields: set[str], label: str) -> dict:
    require(isinstance(value, dict) and bool(value), f'{label}: empty or non-object JSON')
    require(fields <= value.keys(), f'{label}: missing fields {fields - value.keys()}')
    return value


def nonempty(value: Any, label: str) -> list:
    require(isinstance(value, list) and bool(value), f'{label}: empty or non-list records')
    return value


def string(value: Any, label: str) -> str:
    require(isinstance(value, str) and bool(value.strip()), f'{label}: nonempty string required')
    return value


def integer(value: Any, label: str, minimum: int = 0) -> int:
    require(type(value) is int and value >= minimum, f'{label}: integer >= {minimum} required')
    return value


def relative_path(root: Path, name: Any) -> Path:
    """Only normalized relative POSIX paths, never symlinks or traversal."""
    string(name, 'artifact path')
    rel = PurePosixPath(name)
    require(not rel.is_absolute() and '\\' not in name and ':' not in name and '..' not in rel.parts,
            'Unsafe artifact path')
    require(rel.as_posix() == name and name != '.', 'Noncanonical artifact path')
    path = root / name
    require(path.resolve().is_relative_to(root.resolve()), 'Artifact escapes root')
    require(not any(p.is_symlink() for p in [path, *path.parents] if p != root.parent), 'Symlink evidence not supported')
    return path


def severity_counts(records: Any) -> dict[str, int]:
    """One authoritative count used by JSON and every report section."""
    seen = set()
    counts = Counter()
    for record in nonempty(records, 'findings'):
        item = obj(record, {'id', 'severity'}, 'finding')
        key = string(item['id'], 'finding id')
        require(key not in seen, 'Duplicate finding ID')
        seen.add(key)
        require(item['severity'] in SEVERITIES, 'Invalid severity')
        counts[item['severity']] += 1
    return {s: counts[s] for s in SEVERITIES}


def finite_nonnegative(value: Any, label: str) -> None:
    require(type(value) in (int, float) and math.isfinite(value) and value >= 0, f'{label}: invalid number')
