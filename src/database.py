"""Portable SQLite connections, schema version checks and explicit transactions."""
from contextlib import contextmanager
from pathlib import Path
from collections.abc import Iterator
import hashlib
import os
import sqlite3

from .config import ROOT

SCHEMA_VERSION = 1
SCHEMA_PATH = ROOT / 'database/schema.sql'


def database_path(path: str | Path | None = None) -> Path:
    """Explicit path > VN2_DB_PATH > repository-local database; independent of cwd."""
    value = Path(path or os.environ.get('VN2_DB_PATH', str(ROOT/'database/vn2.sqlite3')))
    return (value if value.is_absolute() else ROOT/value).resolve()


@contextmanager
def connect(path: str | Path | None = None, *, readonly: bool = False) -> Iterator[sqlite3.Connection]:
    """Enable FK enforcement on every connection, close deterministically, never auto-commit."""
    target = database_path(path)
    if readonly:
        connection = sqlite3.connect(target.as_uri()+'?mode=ro', uri=True, timeout=30)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(target, timeout=30)
    connection.row_factory = sqlite3.Row
    try:
        connection.execute('PRAGMA foreign_keys=ON')
        connection.execute('PRAGMA busy_timeout=30000')
        if readonly:
            connection.execute('PRAGMA query_only=ON')
        else:
            connection.execute('PRAGMA journal_mode=WAL')
        yield connection
    finally:
        connection.close()


def initialize(path: str | Path | None = None) -> Path:
    """Create schema atomically; reject unknown versions/hash instead of silently migrating."""
    if sqlite3.sqlite_version_info < (3,37,0):
        raise RuntimeError('SQLite >= 3.37 required for STRICT tables')
    sql = SCHEMA_PATH.read_text(encoding='utf-8')
    digest = hashlib.sha256(SCHEMA_PATH.read_bytes()).hexdigest()
    with connect(path) as connection:
        version = connection.execute('PRAGMA user_version').fetchone()[0]
        if version not in (0, SCHEMA_VERSION):
            raise ValueError(f'Unsupported database version {version}; explicit migration required')
        if version:
            info = connection.execute('SELECT version,schema_sha256 FROM SchemaInfo WHERE singleton=1').fetchone()
            if not info or tuple(info) != (SCHEMA_VERSION,digest):
                raise ValueError('Schema fingerprint changed; use a new DB or explicit migration')
            return database_path(path)
        tables = connection.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").fetchall()
        if tables:
            raise ValueError('Refusing initialization over an unknown existing schema')
        try:
            connection.executescript('BEGIN IMMEDIATE;\n'+sql)
            connection.execute('INSERT INTO SchemaInfo VALUES(1,?,?)',(SCHEMA_VERSION,digest))
            connection.execute(f'PRAGMA user_version={SCHEMA_VERSION}')
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
    return database_path(path)


@contextmanager
def transaction(connection: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """One atomic import; nested transactions are deliberately rejected."""
    if connection.in_transaction:
        raise RuntimeError('Nested import transaction is not supported')
    connection.execute('BEGIN IMMEDIATE')
    try:
        yield connection
        connection.commit()
    except BaseException:
        connection.rollback()
        raise
