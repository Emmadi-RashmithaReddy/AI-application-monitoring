from datetime import datetime, timedelta, timezone

from rca.thresholds import HEALTHY_THRESHOLDS

# Words in a log message that point to each kind of problem.
LOG_KEYWORDS = {
    "database_overload": [
        "slow query", "query took", "timeout", "too many connections",
        "connection pool", "deadlock", "lock wait",
    ],
    "database_connection_failure": [
        "connection failed", "connection refused", "could not connect",
        "connection lost", "connection reset",
    ],
    "high_api_latency": [
        "slow response", "request took", "upstream timeout", "gateway timeout", "latency",
    ],
    "memory_spike": ["out of memory", "memory", "memoryerror"],
    "high_cpu_usage": ["cpu", "thread pool exhausted", "high load"],
}


def is_above_limit(metrics: dict, name: str) -> bool:
    """True when the metric exists and is above its healthy limit."""
    value = metrics.get(name)
    if value is None:
        return False
    return value > HEALTHY_THRESHOLDS[name]


def parse_time(value: str | None) -> datetime | None:
    """Turn a timestamp text into a date-time (None if it cannot be read)."""
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def filter_recent_logs(logs: list[dict], minutes: int = 10, now: datetime | None = None) -> list[dict]:
    """Keep logs from the last N minutes (logs with an unreadable time are kept)."""
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(minutes=minutes)
    recent = []
    for log in logs:
        moment = parse_time(log.get("timestamp"))
        if moment is None or moment >= cutoff:
            recent.append(log)
    return recent


def find_related_logs(logs: list[dict], cause: str) -> list[dict]:
    """Return WARNING/ERROR logs whose message mentions a keyword for this cause."""
    keywords = LOG_KEYWORDS.get(cause, [])
    matches = []
    for log in logs:
        if log.get("level") not in ("WARNING", "ERROR"):
            continue
        text = str(log.get("message", "")).lower()
        if any(keyword in text for keyword in keywords):
            matches.append(log)
    return matches


if __name__ == "__main__":
    now_text = datetime.now(timezone.utc).isoformat()
    sample_logs = [
        {"timestamp": now_text, "level": "WARNING", "message": "Database query took 3200 ms"},
        {"timestamp": now_text, "level": "ERROR", "message": "Database timeout while saving order"},
        {"timestamp": now_text, "level": "INFO", "message": "Customer logged in"},
    ]
    related = find_related_logs(filter_recent_logs(sample_logs), "database_overload")
    print("Related to database_overload:", [log["message"] for log in related])
    print("CPU 96 above limit?", is_above_limit({"cpu_percent": 96}, "cpu_percent"))