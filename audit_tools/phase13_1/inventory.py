"""Filesystem and Git inventory. Gitignore is metadata, never an exemption."""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
from .contracts import EvidenceError, require, sha256

ENV_ROOTS = ('.git/', '.venv/', 'reports/qa/clean_env/', 'reports/qa/work/', 'reports/qa/wheelhouse/')
CACHE_NAMES = {'__pycache__', '.pytest_cache', '.mypy_cache', 'mypy_cache', '.ipynb_checkpoints'}
EXECUTABLE = {'.py', '.pyw', '.ipynb', '.ps1', '.bat', '.cmd', '.sh', '.exe', '.dll', '.pyd', '.so', '.js', '.ts', '.sql'}
NEW_DOCS = {'docs/PHASE13_1_PLAN.md', 'docs/PHASE13_1_REMEDIATION.md',
            'docs/PHASE13_1_COMPLETION_REPORT.md', 'docs/V2_EXPERIMENT_PROTOCOL_AMENDMENT_13_1.md'}


def allowed_new(path: str) -> bool:
    """Only the explicit implementation namespace can contain new executable code."""
    if path.startswith('audit_tools/phase13_1/') or path == 'audit_tools/__init__.py':
        return True
    if path in NEW_DOCS:
        return True
    if path.startswith('reports/phase13_remediation/'):
        return Path(path).suffix.lower() not in EXECUTABLE
    return False


def filesystem(root: Path) -> dict[str, str]:
    """Inspect source even inside caches, rejecting symbolic links; skip declared envs."""
    result = {}
    for base, dirs, names in os.walk(root):
        kept = []
        for name in dirs:
            path = Path(base) / name
            rel = path.relative_to(root).as_posix() + '/'
            if rel.startswith(ENV_ROOTS):
                continue
            require(not path.is_symlink(), f'Symlink directory not supported: {rel}')
            kept.append(name)
        dirs[:] = kept
        for name in names:
            path = Path(base) / name
            rel = path.relative_to(root).as_posix()
            require(not path.is_symlink(), f'Symlink file not supported: {rel}')
            cached = bool(set(path.relative_to(root).parts) & CACHE_NAMES)
            if cached and path.suffix.lower() not in EXECUTABLE:
                continue
            # .py hidden inside __pycache__ is deliberately still inventoried.
            result[rel] = sha256(path)
    return result


def git_inventory(root: Path) -> dict[str, list[str]]:
    """Query tracked, untracked and ignored independently; failure is not an empty diff."""
    result = {}
    for name, options in [('tracked', []), ('untracked', ['--others', '--exclude-standard']),
                          ('ignored', ['--others', '--ignored', '--exclude-standard'])]:
        run = subprocess.run(['git', 'ls-files', '-z', *options], cwd=root, capture_output=True, check=False)
        require(run.returncode == 0, 'Git inventory failed')
        result[name] = sorted(p for p in run.stdout.decode('utf-8').split('\0') if p and not p.startswith(ENV_ROOTS))
    return result


def verify_inventory(root: Path, baseline: dict[str, str], mutable: set[str] | None = None) -> dict:
    """Detect additions/deletions/content edits and rename pairs using actual bytes."""
    require(isinstance(baseline, dict) and bool(baseline), 'Empty inventory baseline')
    mutable = mutable or set()
    actual = filesystem(root)
    git = git_inventory(root)
    added = sorted(set(actual) - set(baseline))
    removed = sorted(set(baseline) - set(actual))
    changed = sorted(p for p in baseline.keys() & actual.keys() if baseline[p] != actual[p])
    unexpected_added = [p for p in added if not allowed_new(p)]
    unexpected_changed = [p for p in changed if p not in mutable]
    renames = [{'from':old, 'to':new} for old in removed for new in added if baseline[old] == actual[new]]
    return {'status':'passed' if not (removed or unexpected_added or unexpected_changed) else 'failed',
            'added':added, 'removed':removed, 'changed':changed, 'unexpected_added':unexpected_added,
            'unexpected_changed':unexpected_changed, 'possible_renames':renames,
            'git':git, 'inventory_files':len(actual),
            'allowlist':{'environment_roots':ENV_ROOTS, 'cache_names':sorted(CACHE_NAMES),
                         'mutable':sorted(mutable), 'new_docs':sorted(NEW_DOCS),
                         'source_namespace':'audit_tools/phase13_1',
                         'output_namespace':'reports/phase13_remediation (non-executable artifacts only)'}}
