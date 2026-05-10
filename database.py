import sqlite3
from datetime import datetime
from pathlib import Path

DEFAULT_DB_PATH = Path(__file__).parent / "stock_app.db"


def _connect(path):
    conn = sqlite3.connect(str(path))
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path=DEFAULT_DB_PATH):
    with _connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stock_symbol TEXT NOT NULL,
                search_date TEXT NOT NULL
            )
            """
        )


def record_search(symbol, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:
        conn.execute(
            "INSERT INTO search_history (stock_symbol, search_date) VALUES (?, ?)",
            (symbol.upper().strip(), datetime.now().isoformat(timespec="seconds")),
        )


def recent_searches(limit=10, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:
        rows = conn.execute(
            "SELECT stock_symbol, search_date FROM search_history "
            "ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return rows


def distinct_recent_symbols(limit=10, path=DEFAULT_DB_PATH):
    with _connect(path) as conn:
        rows = conn.execute(
            """
            SELECT stock_symbol, MAX(search_date) AS last_seen
            FROM search_history
            GROUP BY stock_symbol
            ORDER BY last_seen DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return rows
