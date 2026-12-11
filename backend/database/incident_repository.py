import json
from datetime import datetime, timezone

from backend.database.connection import get_connection
from backend.database.repository import get_or_create_application


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def create_incident(
    application_name: str,
    affected_service: str,
    severity: str,
    probable_cause: str | None = None,
    is_simulated: bool = False,
) -> int:
    """Create an incident (status starts as 'Investigating') and return its id."""
    application_id = get_or_create_application(application_name)
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO incidents (application_id, affected_service, severity, status, "
            "probable_cause, detected_at, is_simulated) VALUES (?, ?, ?, 'Investigating', ?, ?, ?)",
            (application_id, affected_service, severity, probable_cause, _now(), int(is_simulated)),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def save_root_cause_result(incident_id: int, analysis: dict) -> int:
    """Save the root cause analysis of an incident."""
    details = {
        key: analysis.get(key)
        for key in ("supporting_evidence", "missing_evidence", "related_metrics",
                    "related_logs", "other_candidates", "score_note")
    }
    connection = get_connection()
    try:
        cursor = connection.execute(
            "INSERT INTO root_cause_results (incident_id, probable_cause, evidence_score, "
            "evidence_json, explanation, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (incident_id, analysis["probable_cause"], analysis["evidence_score"],
             json.dumps(details), analysis.get("explanation"), _now()),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def save_recommendations(incident_id: int, recommendations: list[dict]) -> None:
    """Save the troubleshooting steps of an incident."""
    connection = get_connection()
    try:
        connection.executemany(
            "INSERT INTO recommendations (incident_id, priority, action, created_at) VALUES (?, ?, ?, ?)",
            [(incident_id, item["priority"], item["action"], _now()) for item in recommendations],
        )
        connection.commit()
    finally:
        connection.close()


def get_incident(incident_id: int) -> dict | None:
    """Return one incident with its root cause result and recommendations."""
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT i.id, a.name AS application_name, i.affected_service, i.severity, i.status, "
            "i.probable_cause, i.detected_at, i.resolved_at, i.is_simulated "
            "FROM incidents i JOIN applications a ON a.id = i.application_id WHERE i.id = ?",
            (incident_id,),
        ).fetchone()
        if row is None:
            return None
        incident = dict(row)
        incident["is_simulated"] = bool(incident["is_simulated"])

        analysis = connection.execute(
            "SELECT probable_cause, evidence_score, evidence_json, explanation, created_at "
            "FROM root_cause_results WHERE incident_id = ? ORDER BY id DESC LIMIT 1",
            (incident_id,),
        ).fetchone()
        if analysis:
            data = dict(analysis)
            data["evidence"] = json.loads(data.pop("evidence_json") or "{}")
            incident["root_cause"] = data
        else:
            incident["root_cause"] = None

        steps = connection.execute(
            "SELECT priority, action FROM recommendations WHERE incident_id = ? ORDER BY priority",
            (incident_id,),
        ).fetchall()
        incident["recommendations"] = [dict(step) for step in steps]
        return incident
    finally:
        connection.close()


def list_incidents(status: str | None = None, limit: int = 20) -> list[dict]:
    """Newest incidents first, optionally filtered by status."""
    query = (
        "SELECT i.id, a.name AS application_name, i.affected_service, i.severity, i.status, "
        "i.probable_cause, i.detected_at, i.resolved_at, i.is_simulated "
        "FROM incidents i JOIN applications a ON a.id = i.application_id"
    )
    parameters: list = []
    if status:
        query += " WHERE i.status = ?"
        parameters.append(status)
    query += " ORDER BY i.detected_at DESC LIMIT ?"
    parameters.append(limit)

    connection = get_connection()
    try:
        rows = connection.execute(query, parameters).fetchall()
    finally:
        connection.close()
    incidents = []
    for row in rows:
        item = dict(row)
        item["is_simulated"] = bool(item["is_simulated"])
        incidents.append(item)
    return incidents


def update_incident(
    incident_id: int,
    status: str | None = None,
    severity: str | None = None,
    probable_cause: str | None = None,
) -> dict | None:
    """Change an incident. Returns the updated incident, or None if it does not exist."""
    fields: list[str] = []
    values: list = []
    if status:
        fields.append("status = ?")
        values.append(status)
        if status == "Resolved":
            fields.append("resolved_at = ?")
            values.append(_now())
        else:
            fields.append("resolved_at = NULL")
    if severity:
        fields.append("severity = ?")
        values.append(severity)
    if probable_cause:
        fields.append("probable_cause = ?")
        values.append(probable_cause)

    if fields:
        connection = get_connection()
        try:
            cursor = connection.execute(
                f"UPDATE incidents SET {', '.join(fields)} WHERE id = ?", (*values, incident_id)
            )
            connection.commit()
            if cursor.rowcount == 0:
                return None
        finally:
            connection.close()
    return get_incident(incident_id)


if __name__ == "__main__":
    new_id = create_incident("Local Computer", "demo_app", "High", "Database overload", is_simulated=True)
    print("Created incident:", new_id)
    update_incident(new_id, status="Identified")
    print("Status now:", get_incident(new_id)["status"])
    update_incident(new_id, status="Resolved")
    print("Resolved time set:", get_incident(new_id)["resolved_at"] is not None)
    print("Incidents in database:", len(list_incidents()))