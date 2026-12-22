"""Create and access the private SQLite database for this POS terminal.

Each installed terminal gets its own data directory and database file.
Do not put this database in the application installation directory.
"""
from __future__ import annotations

import os
import sqlite3
import uuid
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_FILE = PROJECT_ROOT / "retail_pos" / "local_schema.sql"


def terminal_data_dir() -> Path:
    """Return a per-machine data directory that survives application upgrades."""
    base = os.getenv("PROGRAMDATA") or str(Path.home() / "AppData" / "Local")
    path = Path(base) / "RetailPOS" / "Terminal"
    path.mkdir(parents=True, exist_ok=True)
    return path


def database_path() -> Path:
    return terminal_data_dir() / "terminal.sqlite3"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(database_path(), timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA busy_timeout = 15000")
    return connection


def initialise_local_database() -> str:
    """Create local tables and a stable terminal identity; return terminal ID."""
    if not SCHEMA_FILE.is_file():
        raise FileNotFoundError(f"Local database schema not found: {SCHEMA_FILE}")

    with get_connection() as connection:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        row = connection.execute(
            "SELECT terminal_id FROM terminal_info LIMIT 1"
        ).fetchone()
        if row:
            return str(row["terminal_id"])

        terminal_id = str(uuid.uuid4())
        terminal_name = os.getenv("RETAIL_POS_TERMINAL_NAME") or os.getenv("COMPUTERNAME") or "POS Terminal"
        connection.execute(
            "INSERT INTO terminal_info (terminal_id, terminal_name) VALUES (?, ?)",
            (terminal_id, terminal_name),
        )
        return terminal_id


if __name__ == "__main__":
    print(f"Local database: {database_path()}")
    print(f"Terminal ID: {initialise_local_database()}")
