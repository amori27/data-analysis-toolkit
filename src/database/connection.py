import logging
import sqlite3
from pathlib import Path

logger = logging.getLogger(__name__)

DB_DIR = Path(__file__).resolve().parent.parent.parent / "data"
DB_PATH = DB_DIR / "analysis.db"


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    if isinstance(db_path, str):
        conn = sqlite3.connect(db_path)
    else:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.row_factory = sqlite3.Row
    return conn


def execute_query(conn: sqlite3.Connection, query: str, params: tuple = ()) -> list[sqlite3.Row]:
    cursor = conn.execute(query, params)
    return cursor.fetchall()


def execute_script(conn: sqlite3.Connection, script: str):
    conn.executescript(script)
    conn.commit()
