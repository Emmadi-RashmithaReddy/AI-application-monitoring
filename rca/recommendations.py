# Troubleshooting steps for each cause (most important first).
# To support a new cause later, add one more entry here.
RECOMMENDATIONS = {
    "database_overload": [
        "Check slow database queries (slow query log, long-running queries).",
        "Inspect active database connections and connection pool usage.",
        "Review recent database changes (schema changes, new deployments, missing indexes).",
        "Optimize the most expensive queries and add indexes where needed.",
        "Monitor database CPU and query latency after each change.",
    ],
    "database_connection_failure": [
        "Check that the database service is running and reachable.",
        "Verify connection settings (host, port, credentials) and recent config changes.",
        "Check connection limits and whether the connection pool is exhausted.",
        "Review network and firewall rules between the application and the database.",
        "Restart the pool or service only after finding the cause, then watch the logs.",
    ],
    "high_api_latency": [
        "Find which endpoints are slowest using the metrics and logs.",
        "Check external services the API calls (for example, the payment gateway).",
        "Review recent code or deployment changes.",
        "Look for blocking code; add caching or timeouts where it helps.",
        "Monitor response time after the fix.",
    ],
    "memory_spike": [
        "Find which process is using the most memory.",
        "Look for memory leaks (objects that keep growing, large caches).",
        "Review recent changes that load large amounts of data.",
        "Restart the affected service for temporary relief and set memory limits.",
        "Monitor memory usage after the change.",
    ],
    "high_cpu_usage": [
        "Find which process or request is using the most CPU.",
        "Look for heavy loops, expensive calculations or a traffic spike.",
        "Review recent code or deployment changes.",
        "Optimize or cache heavy work; consider adding capacity.",
        "Monitor CPU usage after the change.",
    ],
}

DEFAULT_RECOMMENDATIONS = [
    "Check the latest logs for errors around the time of the anomaly.",
    "Compare the current metrics with a healthy baseline.",
    "Review recent deployments and configuration changes.",
    "Collect more metrics and logs, then run the analysis again.",
]


def get_recommendations(cause_key: str | None) -> list[dict]:
    """Return numbered troubleshooting steps for a cause (a general list if unknown)."""
    actions = RECOMMENDATIONS.get(cause_key, DEFAULT_RECOMMENDATIONS)
    return [{"priority": number, "action": text} for number, text in enumerate(actions, start=1)]


def add_recommendations(analysis: dict) -> dict:
    """Return the root cause analysis result together with its recommendations."""
    return {**analysis, "recommendations": get_recommendations(analysis.get("cause_key"))}


if __name__ == "__main__":
    from datetime import datetime, timezone

    from rca.root_cause import analyze

    metrics = {"cpu_percent": 55, "memory_percent": 60, "api_response_time_ms": 3800,
               "db_response_time_ms": 3200, "error_rate": 12, "db_connection_failures": 0}
    logs = [{"timestamp": datetime.now(timezone.utc).isoformat(), "level": "WARNING",
             "service_name": "demo_app", "message": "Database query took 3200 ms"}]
    result = add_recommendations(analyze(metrics, logs))
    print(f"Probable cause: {result['probable_cause']} (evidence score {result['evidence_score']}/100)")
    for item in result["recommendations"]:
        print(f"{item['priority']}. {item['action']}")