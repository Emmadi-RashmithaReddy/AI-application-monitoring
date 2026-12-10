from dataclasses import dataclass
from datetime import datetime, timezone

from rca.correlation import filter_recent_logs, find_related_logs, is_above_limit
from rca.thresholds import HEALTHY_THRESHOLDS

MIN_EVIDENCE_SCORE = 40
SCORE_NOTE = (
    "Evidence score = points of matched checks / total points x 100. "
    "It is a rule-based score, not a calibrated probability."
)


@dataclass(frozen=True)
class Check:
    """One piece of evidence, worth some points."""

    weight: int
    description: str
    metric: str | None = None         # this metric must be ABOVE its healthy limit
    metric_normal: str | None = None  # this metric must be at or BELOW its healthy limit
    needs_logs: bool = False          # related WARNING/ERROR logs must exist


# To add a new cause later, add one more entry here.
RULES = {
    "database_overload": {
        "title": "Database overload",
        "checks": [
            Check(30, "Database response time is above its healthy limit", metric="db_response_time_ms"),
            Check(20, "API response time is above its healthy limit", metric="api_response_time_ms"),
            Check(20, "Error rate is above its healthy limit", metric="error_rate"),
            Check(30, "Logs mention slow queries or database timeouts", needs_logs=True),
        ],
    },
    "database_connection_failure": {
        "title": "Database connection failure",
        "checks": [
            Check(40, "Database connection failures were recorded", metric="db_connection_failures"),
            Check(20, "Error rate is above its healthy limit", metric="error_rate"),
            Check(40, "Logs mention failed or refused database connections", needs_logs=True),
        ],
    },
    "high_api_latency": {
        "title": "High API latency",
        "checks": [
            Check(40, "API response time is above its healthy limit", metric="api_response_time_ms"),
            Check(30, "Database response time is normal (the delay is not the database)",
                  metric_normal="db_response_time_ms"),
            Check(30, "Logs mention slow responses or gateway timeouts", needs_logs=True),
        ],
    },
    "memory_spike": {
        "title": "Memory spike",
        "checks": [
            Check(60, "Memory usage is above its healthy limit", metric="memory_percent"),
            Check(20, "API response time is above its healthy limit", metric="api_response_time_ms"),
            Check(20, "Logs mention memory problems", needs_logs=True),
        ],
    },
    "high_cpu_usage": {
        "title": "High CPU usage",
        "checks": [
            Check(60, "CPU usage is above its healthy limit", metric="cpu_percent"),
            Check(20, "API response time is above its healthy limit", metric="api_response_time_ms"),
            Check(20, "Logs mention high CPU or load", needs_logs=True),
        ],
    },
}


def _check_passed(check: Check, metrics: dict, related_logs: list[dict]) -> bool:
    if check.metric is not None:
        return is_above_limit(metrics, check.metric)
    if check.metric_normal is not None:
        value = metrics.get(check.metric_normal)
        return value is not None and value <= HEALTHY_THRESHOLDS[check.metric_normal]
    if check.needs_logs:
        return len(related_logs) > 0
    return False


def evaluate_cause(cause: str, metrics: dict, related_logs: list[dict]) -> dict:
    """Score one possible cause using its checks."""
    rule = RULES[cause]
    total_points = sum(check.weight for check in rule["checks"])
    earned_points = 0
    evidence = []
    metric_names = []
    for check in rule["checks"]:
        matched = _check_passed(check, metrics, related_logs)
        if matched:
            earned_points += check.weight
        evidence.append({"description": check.description, "points": check.weight, "matched": matched})
        for name in (check.metric, check.metric_normal):
            if name and name not in metric_names:
                metric_names.append(name)
    return {
        "cause": cause,
        "title": rule["title"],
        "evidence_score": round(100 * earned_points / total_points),
        "evidence": evidence,
        "related_metrics": {name: metrics.get(name) for name in metric_names},
        "related_logs": related_logs,
    }


def analyze(metrics: dict, logs: list[dict] | None = None, window_minutes: int = 10) -> dict:
    """Find the probable root cause from metrics and recent logs."""
    recent_logs = filter_recent_logs(logs or [], minutes=window_minutes)
    candidates = [
        evaluate_cause(cause, metrics, find_related_logs(recent_logs, cause))
        for cause in RULES
    ]
    candidates.sort(key=lambda item: item["evidence_score"], reverse=True)
    best = candidates[0]
    ranking = [
        {"cause": item["title"], "evidence_score": item["evidence_score"]}
        for item in candidates
        if item["evidence_score"] > 0
    ]
    analyzed_at = datetime.now(timezone.utc).isoformat()

    if best["evidence_score"] < MIN_EVIDENCE_SCORE:
        return {
            "probable_cause": "Undetermined",
            "cause_key": None,
            "evidence_score": best["evidence_score"],
            "score_note": SCORE_NOTE,
            "supporting_evidence": [],
            "missing_evidence": [],
            "related_metrics": {},
            "related_logs": [],
            "explanation": (
                f"No cause reached the minimum evidence score of {MIN_EVIDENCE_SCORE}. "
                "The data does not clearly point to one of the known causes."
            ),
            "other_candidates": ranking,
            "analyzed_at": analyzed_at,
        }

    matched = [item for item in best["evidence"] if item["matched"]]
    missing = [item for item in best["evidence"] if not item["matched"]]
    explanation = (
        f"{best['title']} is the most likely cause: {len(matched)} of {len(best['evidence'])} "
        f"checks matched ({'; '.join(item['description'] for item in matched)}). "
        "This is a rule-based estimate, not a proven cause."
    )
    log_fields = ("timestamp", "level", "service_name", "message")
    return {
        "probable_cause": best["title"],
        "cause_key": best["cause"],
        "evidence_score": best["evidence_score"],
        "score_note": SCORE_NOTE,
        "supporting_evidence": matched,
        "missing_evidence": missing,
        "related_metrics": best["related_metrics"],
        "related_logs": [{key: log.get(key) for key in log_fields} for log in best["related_logs"]],
        "explanation": explanation,
        "other_candidates": ranking[1:],
        "analyzed_at": analyzed_at,
    }


if __name__ == "__main__":
    now_text = datetime.now(timezone.utc).isoformat()

    def log(level: str, message: str) -> dict:
        return {"timestamp": now_text, "level": level, "service_name": "demo_app", "message": message}

    scenarios = {
        "A database overload": (
            {"cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
             "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0},
            [log("WARNING", "Database query took 3200 ms"),
             log("ERROR", "Database timeout while saving order")],
        ),
        "B high API latency": (
            {"cpu_percent": 45, "memory_percent": 55, "api_response_time_ms": 3500,
             "db_response_time_ms": 150, "error_rate": 2, "db_connection_failures": 0},
            [log("WARNING", "Slow response from payment gateway: request took 3400 ms")],
        ),
        "C memory spike": (
            {"cpu_percent": 50, "memory_percent": 93, "api_response_time_ms": 1500,
             "db_response_time_ms": 140, "error_rate": 3, "db_connection_failures": 0},
            [log("ERROR", "MemoryError: out of memory while loading cart cache")],
        ),
        "D healthy system": (
            {"cpu_percent": 40, "memory_percent": 50, "api_response_time_ms": 200,
             "db_response_time_ms": 80, "error_rate": 1, "db_connection_failures": 0},
            [],
        ),
    }
    for name, (metrics, logs) in scenarios.items():
        result = analyze(metrics, logs)
        print(f"{name}: {result['probable_cause']} (evidence score {result['evidence_score']}/100)")