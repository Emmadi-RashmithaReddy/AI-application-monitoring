from datetime import datetime, timezone

from backend.database.connection import get_connection


def save_log(
    service_name: str,
    level: str,
    message: str,
    application_id: int | None = None,
    incident_id: int | None = None,
    timestamp: str | None = None,
    is_simulated: bool = False,
) -> int:
    """Save one log message and return its new id."""
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO logs "
            "(application_id, incident_id, timestamp, service_name, level, message, is_simulated) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                application_id,
                incident_id,
                timestamp or datetime.now(timezone.utc).isoformat(),
                service_name,
                level,
                message,
                int(is_simulated),
            ),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_recent_logs(
    limit: int = 20,
    level: str | None = None,
    service_name: str | None = None,
) -> list[dict]:
    """Return the newest logs first, optionally filtered by level or service."""
    query = (
        "SELECT id, application_id, incident_id, timestamp, service_name, "
        "level, message, is_simulated FROM logs"
    )
    conditions = []
    parameters = []
    if level:
        conditions.append("level = ?")
        parameters.append(level)
    if service_name:
        conditions.append("service_name = ?")
        parameters.append(service_name)
    if conditions:
        query += " WHERE " + " AND ".join(conditions)
    query += " ORDER BY timestamp DESC LIMIT ?"
    parameters.append(limit)

    connection = get_connection()
    try:
        rows = connection.execute(query, parameters).fetchall()
    finally:
        connection.close()

    logs = []
    for row in rows:
        item = dict(row)
        item["is_simulated"] = bool(item["is_simulated"])
        logs.append(item)
    return logs