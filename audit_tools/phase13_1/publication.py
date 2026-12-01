"""Write-once run reservations, private staging, final manifests and preserved failures."""
from __future__ import annotations

from datetime import datetime
import json
import os
from pathlib import Path
import re
import traceback
from uuid import uuid4
from zoneinfo import ZoneInfo
from .contracts import SCHEMA_VERSION, EvidenceError, require, sha256

WORKSPACE = Path(__file__).resolve().parents[2]


def safe_output(path: Path, workspace: Path | None = None) -> None:
    """Apply the real-workspace boundary even when API callers omit/override workspace."""
    destination=path.resolve()
    for root in {WORKSPACE.resolve(), *(set() if workspace is None else {workspace.resolve()})}:
        if destination.is_relative_to(root):
            require(destination.is_relative_to(root/'reports/phase13_remediation'),
                    'Frozen workspace output forbidden; use remediation namespace')
    require(not any((parent/'artifact_manifest.json').is_file() for parent in [destination,*destination.parents]),
            'Accepted/sealed evidence directory is write-once')


def run_id() -> str:
    return datetime.now(ZoneInfo('Asia/Saigon')).strftime('%Y%m%dT%H%M%S') + '_' + uuid4().hex


def write_json(path: Path, value: object) -> None:
    """Create a file exactly once; UTF-8 and finite JSON only."""
    safe_output(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write('\n')


def manifest(folder: Path, filename: str = 'artifact_manifest.json', excluded: set[str] | None = None) -> dict:
    excluded = (excluded or set()) | {filename}
    files = {}
    for path in sorted(folder.rglob('*')):
        require(not path.is_symlink(), 'Cannot seal symlink')
        if path.is_file() and path.relative_to(folder).as_posix() not in excluded:
            files[path.relative_to(folder).as_posix()] = {'sha256':sha256(path), 'bytes':path.stat().st_size}
    require(bool(files), 'Cannot seal empty run')
    value = {'schema_version':SCHEMA_VERSION, 'files':files}
    write_json(folder/filename, value)
    return value


class Run:
    """Single-writer run. An ID stays reserved even when the operation fails."""

    def __init__(self, output_dir: Path, identifier: str | None = None, workspace: Path | None = None):
        self.output_dir = output_dir.resolve()
        self.id = identifier or run_id()
        require(bool(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,99}', self.id)), 'Invalid run ID')
        safe_output(self.output_dir,workspace)
        self.destination = self.output_dir/self.id
        self.stage: Path | None = None
        self.published = False

    def __enter__(self) -> 'Run':
        require(not self.destination.exists(), 'Output destination already exists')
        reservations = self.output_dir/'.reservations'
        reservations.mkdir(parents=True, exist_ok=True)
        # mkdir is an exclusive claim; never remove this reservation or reuse failed IDs.
        try:
            (reservations/self.id).mkdir()
        except FileExistsError as error:
            raise EvidenceError('Run ID already reserved') from error
        stages = self.output_dir/'.staging'
        stages.mkdir(exist_ok=True)
        self.stage = stages/(self.id+'_'+uuid4().hex)
        self.stage.mkdir()
        write_json(self.stage/'run.json', {'schema_version':SCHEMA_VERSION, 'run_id':self.id,
                                          'started_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat()})
        return self

    def publish(self) -> Path:
        require(self.stage is not None and not self.published, 'Run not in staging')
        require((self.stage/'artifact_manifest.json').is_file(), 'Final manifest not complete')
        require(not self.destination.exists(), 'Refusing existing output destination')
        # Same filesystem; Windows rename refuses existing destinations. Reservations
        # provide exclusivity among all cooperating writers on other platforms too.
        os.rename(self.stage, self.destination)
        self.published = True
        return self.destination

    def __exit__(self, kind, error, trace) -> bool:
        if not self.published and self.stage is not None:
            # A failed staged run must never retain a success manifest or PASS gate.
            for name in ['artifact_manifest.json', 'acceptance_gate.json']:
                (self.stage/name).unlink(missing_ok=True)
            write_json(self.stage/'failure.json', {'schema_version':SCHEMA_VERSION, 'run_id':self.id,
                'status':'failed', 'error':str(error) if error else 'Run exited without publication'})
            (self.stage/'failure.log').write_text(''.join(traceback.format_exception(kind,error,trace)) if kind else
                                                'Run exited without publication\n', encoding='utf-8')
            manifest(self.stage,'failure_manifest.json')
            failure_dir = self.output_dir/'failures'
            failure_dir.mkdir(exist_ok=True)
            require(not (failure_dir/self.id).exists(), 'Failure destination already exists')
            os.rename(self.stage, failure_dir/self.id)
        return False
