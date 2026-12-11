from datetime import datetime, timezone

from backend.services.analysis_service import decide_severity
from rca.recommendations import get_recommendations
from rca.root_cause import analyze


def make_log(level: str, message: str) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "level": level,
        "service_name": "demo_app",
        "message": message,
    }


def test_database_overload_is_found():
    metrics = {"cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
               "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0}
    result = analyze(metrics, [make_log("WARNING", "Database query took 3200 ms")])
    assert result["cause_key"] == "database_overload"
    assert result["evidence_score"] == 100


def test_high_api_latency_is_found():
    metrics = {"cpu_percent": 45, "memory_percent": 55, "api_response_time_ms": 3500,
               "db_response_time_ms": 150, "error_rate": 2, "db_connection_failures": 0}
    logs = [make_log("WARNING", "Slow response from payment gateway: request took 3400 ms")]
    assert analyze(metrics, logs)["cause_key"] == "high_api_latency"


def test_memory_spike_is_found():
    metrics = {"cpu_percent": 50, "memory_percent": 93, "api_response_time_ms": 1500,
               "db_response_time_ms": 140, "error_rate": 3, "db_connection_failures": 0}
    logs = [make_log("ERROR", "MemoryError: out of memory while loading cart cache")]
    assert analyze(metrics, logs)["cause_key"] == "memory_spike"


def test_healthy_system_is_undetermined():
    metrics = {"cpu_percent": 40, "memory_percent": 50, "api_response_time_ms": 200,
               "db_response_time_ms": 80, "error_rate": 1, "db_connection_failures": 0}
    result = analyze(metrics, [])
    assert result["probable_cause"] == "Undetermined"
    assert result["cause_key"] is None


def test_recommendations_are_numbered_and_have_a_fallback():
    steps = get_recommendations("database_overload")
    assert len(steps) == 5 and steps[0]["priority"] == 1
    assert len(get_recommendations(None)) > 0


def test_severity_rule():
    assert decide_severity({"cpu_percent": 40, "memory_percent": 50}) == "Low"
    assert decide_severity({"cpu_percent": 90, "memory_percent": 88}) == "Medium"
    worst = {"cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
             "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0}
    assert decide_severity(worst) == "Critical"