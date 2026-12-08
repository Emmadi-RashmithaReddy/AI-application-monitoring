from datetime import datetime, timezone

import psutil


def collect_system_metrics() -> dict:
    """Read the REAL CPU and memory usage of this computer."""
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "cpu_percent": psutil.cpu_percent(interval=1),  # measured over 1 second
        "memory_percent": psutil.virtual_memory().percent,
        "data_source": "system",  # real measurement, not simulated
    }


if __name__ == "__main__":
    print(collect_system_metrics())