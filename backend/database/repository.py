from backend.database.connection import get_connection


def get_or_create_application(name: str, description: str = "") -> int:
    """Return the id of an application, creating it if it does not exist."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT id FROM applications WHERE name = ?", (name,)
        ).fetchone()
        if row:
            return row["id"]
        cursor = connection.execute(
            "INSERT INTO applications (name, description) VALUES (?, ?)",
            (name, description),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def save_metric(
    application_id: int,
    timestamp: str,
    cpu_percent: float,
    memory_percent: float,
    data_source: str = "system",
) -> int:
    """Save one metric reading and return its new id."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO metrics "
            "(application_id, timestamp, cpu_percent, memory_percent, data_source) "
            "VALUES (?, ?, ?, ?, ?)",
            (application_id, timestamp, cpu_percent, memory_percent, data_source),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_recent_metrics(limit: int = 10) -> list[dict]:
    """Return the newest metric readings first."""
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT id, timestamp, cpu_percent, memory_percent, data_source "
            "FROM metrics ORDER BY timestamp DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()