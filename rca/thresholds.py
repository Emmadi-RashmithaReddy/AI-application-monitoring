"""Healthy limits used by the root cause engine (and later by recovery checks).

A metric ABOVE its limit counts as unhealthy. These are simple starting values
that can be tuned for a real application.
"""

HEALTHY_THRESHOLDS = {
    "cpu_percent": 80.0,
    "memory_percent": 85.0,
    "api_response_time_ms": 1000.0,
    "db_response_time_ms": 1000.0,
    "error_rate": 5.0,
    "db_connection_failures": 0,
}