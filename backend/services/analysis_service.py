from backend.database.incident_repository import (
    create_incident,
    get_incident,
    save_recommendations,
    save_root_cause_result,
    update_incident,
)
from backend.database.log_repository import get_recent_logs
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

    data_source = "simulated" if is_simulated else "system"
    detection = detect_and_save(metrics, application_name, data_source)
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
    if analysis["cause_key"]:
        update_incident(incident_id, status="Identified")

    return {
        "status": "anomaly",
        "incident_id": incident_id,
        "severity": severity,
        "severity_rule": SEVERITY_RULE,
        "anomaly": anomaly,
        "analysis": analysis,
        "incident": get_incident(incident_id),
    }


if __name__ == "__main__":
    from datetime import datetime, timezone

    sample_metrics = {
        "cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
        "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0,
    }
    sample_logs = [{
        "timestamp": datetime.now(timezone.utc).isoformat(), "level": "WARNING",
        "service_name": "demo_app", "message": "Database query took 3200 ms",
    }]
    result = run_analysis(sample_metrics, sample_logs, affected_service="demo_app", is_simulated=True)
    print("Anomaly status:", result["anomaly"]["status"])
    print("Incident id:", result["incident_id"])
    print("Severity:", result["severity"])
    analysis = result["analysis"]
    print(f"Probable cause: {analysis['probable_cause']} (evidence score {analysis['evidence_score']}/100)")
    print("Recommendations saved:", len(result["incident"]["recommendations"]))