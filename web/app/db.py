import json
import sqlite3
import threading
from contextlib import contextmanager

from . import config

_lock = threading.Lock()
_conn: sqlite3.Connection | None = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY, expires_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS login_attempts (
  ip TEXT PRIMARY KEY, fails INTEGER NOT NULL, locked_until REAL NOT NULL DEFAULT 0, last_fail REAL NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS instances (
  id TEXT PRIMARY KEY, template TEXT NOT NULL, name TEXT NOT NULL,
  status TEXT NOT NULL, ports TEXT NOT NULL, memory_mb INTEGER NOT NULL,
  cpus REAL NOT NULL, container_id TEXT, created_at REAL NOT NULL);
CREATE TABLE IF NOT EXISTS schedules (
  instance_id TEXT PRIMARY KEY, restart_on INTEGER NOT NULL DEFAULT 0, restart_time TEXT NOT NULL DEFAULT '04:00',
  restart_days TEXT NOT NULL DEFAULT '0,1,2,3,4,5,6', backup_on INTEGER NOT NULL DEFAULT 0, backup_time TEXT NOT NULL DEFAULT '03:00',
  backup_days TEXT NOT NULL DEFAULT '0,1,2,3,4,5,6', backup_keep INTEGER NOT NULL DEFAULT 7,
  last_restart TEXT NOT NULL DEFAULT '', last_backup TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS history (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL NOT NULL, instance_id TEXT, event TEXT NOT NULL, detail TEXT);
"""


def init(path: str | None = None) -> None:
    global _conn
    if path is None:
        config.PORTAL_DIR.mkdir(parents=True, exist_ok=True)
        path = str(config.PORTAL_DIR / "portal.db")
    _conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    _conn.row_factory = sqlite3.Row
    _conn.execute("PRAGMA journal_mode=WAL")
    _conn.execute("PRAGMA foreign_keys=ON")
    _conn.executescript(SCHEMA)
    cols = {r["name"] for r in _conn.execute("PRAGMA table_info(instances)")}
    if "env" not in cols:  # migration: instance env (RCON password etc.)
        _conn.execute("ALTER TABLE instances ADD COLUMN env TEXT NOT NULL DEFAULT '{}'")


@contextmanager
def cur():
    assert _conn is not None, "db not initialised"
    with _lock:
        yield _conn


def get_setting(key: str) -> str | None:
    with cur() as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return r["value"] if r else None


def set_setting(key: str, value: str) -> None:
    with cur() as c:
        c.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))


def log_event(instance_id: str | None, event: str, detail: dict | str | None = None) -> None:
    import time
    d = detail if isinstance(detail, str) or detail is None else json.dumps(detail)
    with cur() as c:
        c.execute("INSERT INTO history(ts,instance_id,event,detail) VALUES(?,?,?,?)", (time.time(), instance_id, event, d))
