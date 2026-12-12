from datetime import datetime, timedelta, timezone

from backend.database.connection import get_connection, init_db
from rca.correlation import parse_time


def add_timeline_event(
    incident_id: int,
    event_type: str,
    description: str,
    timestamp: str | None = None,
) -> int:
    """Save one event of an incident (the time defaults to now)."""
    init_db()
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO incident_timeline (incident_id, timestamp, event_type, description) "
            "VALUES (?, ?, ?, ?)",
            (incident_id, timestamp or datetime.now(timezone.utc).isoformat(), event_type, description),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_timeline(incident_id: int) -> list[dict]:
    """Return the events of an incident in time order (oldest first)."""
    init_db()
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT timestamp, event_type, description FROM incident_timeline "
            "WHERE incident_id = ? ORDER BY id",
            (incident_id,),
        ).fetchall()
    finally:
        connection.close()
    events = [dict(row) for row in rows]
    oldest = datetime.min.replace(tzinfo=timezone.utc)
    events.sort(key=lambda event: parse_time(event["timestamp"]) or oldest)
    return events


if __name__ == "__main__":
    from backend.database.incident_repository import create_incident

    incident_id = create_incident("Local Computer", "demo_app", "Low", "Timeline test", is_simulated=True)
    now = datetime.now(timezone.utc)
    # Saved out of order on purpose: the timeline must still come back in time order.
    add_timeline_event(incident_id, "anomaly", "Anomaly detected", (now + timedelta(seconds=10)).isoformat())
    add_timeline_event(incident_id, "metric", "CPU usage increased", now.isoformat())
    add_timeline_event(incident_id, "analysis", "Root cause analysis completed", (now + timedelta(seconds=20)).isoformat())
    for event in get_timeline(incident_id):
        print(event["timestamp"][11:19], "-", event["description"])