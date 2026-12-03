import sqlite3
from pathlib import Path

from backend.config import settings

SCHEMA_FILE = Path(__file__).parent / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Open the database file (creates the data folder if missing)."""
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(settings.database_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    """Create all tables from schema.sql (safe to run many times)."""
    connection = get_connection()
    try:
        connection.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        connection.commit()
    finally:
        connection.close()


def list_tables() -> list[str]:
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return [row["name"] for row in rows]
    finally:
        connection.close()


if __name__ == "__main__":
    init_db()
    print("Database ready:", settings.database_path)
    print("Tables:", ", ".join(list_tables()))