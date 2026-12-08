from backend.database.connection import init_db
from backend.database.repository import (
    get_or_create_application,
    get_recent_metrics,
    save_metric,
)
from monitoring.collector import collect_system_metrics

APPLICATION_NAME = "Local Computer"


def collect_and_store() -> dict:
    """Take one real reading and save it in the database."""
    init_db()
    application_id = get_or_create_application(
        APPLICATION_NAME, "Real CPU and memory of this computer"
    )
    reading = collect_system_metrics()
    save_metric(
        application_id=application_id,
        timestamp=reading["timestamp"],
        cpu_percent=reading["cpu_percent"],
        memory_percent=reading["memory_percent"],
        data_source=reading["data_source"],
    )
    return reading


if __name__ == "__main__":
    collect_and_store()
    print("Saved one reading. Latest rows in the database:")
    for row in get_recent_metrics(3):
        print(row)