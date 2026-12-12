from datetime import datetime, timezone

from backend.database.incident_repository import (
    create_incident,
    get_incident,
    save_recommendations,
    save_root_cause_result,
    update_incident,
)
from backend.database.log_repository import get_recent_logs
from backend.database.timeline_repository import add_timeline_event, get_timeline
from ml.anomaly_detection import detect_and_save
from rca.correlation import is_above_limit
from rca.recommendations import add_recommendations
from rca.root_cause import analyze
from rca.thresholds import HEALTHY_THRESHOLDS

SEVERITY_LEVELS = ["Low", "Medium", "High", "Critical"]
SEVERITY_RULE = (
    "Severity rule: count the metrics above their healthy limit "
    "(4 or more = Critical, 3 = High, 2 = Medium, 0 or 1 = Low). "
    "One level higher if any metric is 3 times over its limit."
)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def decide_severity(metrics: dict) -> str:
    """Pick a severity from how many metrics are unhealthy and how far over the limit."""
    unhealthy = [name for name in HEALTHY_THRESHOLDS if is_above_limit(metrics, name)]
    count = len(unhealthy)
    if count >= 4:
        level = 3
    elif count == 3:
        level = 2
    elif count == 2:
        level = 1
    else:
        level = 0
    for name in unhealthy:
        limit = HEALTHY_THRESHOLDS[name]
        if limit > 0 and metrics[name] >= 3 * limit:
            level = min(level + 1, 3)
            break
    return SEVERITY_LEVELS[level]


def _record_timeline(
    incident_id: int,
    metrics: dict,
    analysis: dict,
    severity: str,
    reading_time: str,
    anomaly_time: str,
    identified: bool,
) -> None:
    """Save the events of this incident in the order they happened."""
    for log in analysis["related_logs"]:
        add_timeline_event(incident_id, "log", f"{log['level']}: {log['message']}", log.get("timestamp"))
    for name, limit in HEALTHY_THRESHOLDS.items():
        if is_above_limit(metrics, name):
            add_timeline_event(
                incident_id, "metric", f"{name} is {metrics[name]} (healthy limit {limit})", reading_time
            )
    add_timeline_event(incident_id, "anomaly", "Anomaly detected by the Isolation Forest model", anomaly_time)
    add_timeline_event(
        incident_id,
        "analysis",
        f"Root cause analysis completed: {analysis['probable_cause']} "
        f"(evidence score {analysis['evidence_score']}/100)",
    )
    add_timeline_event(
        incident_id, "recommendation", f"{len(analysis['recommendations'])} recommendations generated"
    )
    add_timeline_event(incident_id, "incident", f"Incident opened with severity {severity}")
    if identified:
        add_timeline_event(incident_id, "status", "Status changed to Identified")


def run_analysis(
    metrics: dict,
    logs: list[dict] | None = None,
    application_name: str = "Local Computer",
    affected_service: str = "application",
    is_simulated: bool = False,
) -> dict:
    """Detect an anomaly; if found, find the cause, add recommendations and save an incident."""
    if logs is None:
        logs = get_recent_logs(limit=50)

    reading_time = _now()
    data_source = "simulated" if is_simulated else "system"
    detection = detect_and_save(metrics, application_name, data_source)
    anomaly_time = _now()
    anomaly = {
        "status": detection["status"],
        "anomaly_score": float(detection["anomaly_score"]),
        "prediction_id": int(detection["prediction_id"]),
    }

    if detection["status"] == "normal":
        return {
            "status": "normal",
            "message": "No anomaly detected, so no incident was created.",
            "anomaly": anomaly,
            "incident_id": None,
        }

    analysis = add_recommendations(analyze(metrics, logs))
    severity = decide_severity(metrics)
    incident_id = create_incident(
        application_name, affected_service, severity, analysis["probable_cause"], is_simulated
    )
    save_root_cause_result(incident_id, analysis)
    save_recommendations(incident_id, analysis["recommendations"])
    identified = bool(analysis["cause_key"])
    if identified:
        update_incident(incident_id, status="Identified")
    _record_timeline(incident_id, metrics, analysis, severity, reading_time, anomaly_time, identified)

    return {
        "status": "anomaly",
        "incident_id": incident_id,
        "severity": severity,
        "severity_rule": SEVERITY_RULE,
        "anomaly": anomaly,
        "analysis": analysis,
        "incident": get_incident(incident_id),
        "timeline": get_timeline(incident_id),
    }


if __name__ == "__main__":
    sample_metrics = {
        "cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
        "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0,
    }
    sample_logs = [{
        "timestamp": _now(), "level": "WARNING",
        "service_name": "demo_app", "message": "Database query took 3200 ms",
    }]
    result = run_analysis(sample_metrics, sample_logs, affected_service="demo_app", is_simulated=True)
    print("Anomaly status:", result["anomaly"]["status"])
    print("Incident id:", result["incident_id"])
    print("Severity:", result["severity"])
    analysis = result["analysis"]
    print(f"Probable cause: {analysis['probable_cause']} (evidence score {analysis['evidence_score']}/100)")
    print("Timeline:")
    for event in result["timeline"]:
        print(event["timestamp"][11:19], "-", event["description"])