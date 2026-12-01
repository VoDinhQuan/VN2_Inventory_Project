"""Capture actual pytest collection node IDs, independently of terminal formatting."""
import json
import os
from pathlib import Path
from .contracts import SCHEMA_VERSION


def pytest_collection_finish(session) -> None:
    destination = os.environ.get('VN2_AUDIT_COLLECTION')
    if destination:
        with Path(destination).open('x', encoding='utf-8') as handle:
            json.dump({'schema_version':SCHEMA_VERSION, 'nodeids':[item.nodeid for item in session.items]},handle,indent=2)
