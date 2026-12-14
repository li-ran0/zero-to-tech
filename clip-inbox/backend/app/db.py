import sqlite3
from pathlib import Path

from .config import DB_PATH

SCHEMA_FILE = Path(__file__).resolve().parent.parent / "schema.sql"


def get_conn() -> sqlite3.Connection:
    """每次请求新建连接：SQLite 连接不是线程安全的，别全局共享。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")      # 读写不互相阻塞
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))