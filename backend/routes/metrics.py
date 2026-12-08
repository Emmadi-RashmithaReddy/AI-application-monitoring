from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from backend.database.repository import (
    get_or_create_application,
    get_recent_metrics,
    save_metric,
)
from monitoring.store_once import collect_and_store

router = APIRouter(tags=["Metrics"])


class MetricCreate(BaseModel):
    application_name: str = Field(default="Local Computer", min_length=1)
    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    data_source: Literal["system", "demo_app", "simulated"] = "simulated"
    timestamp: datetime | None = None  # must be a real date-time, or leave it out


@router.get("/metrics")
def list_metrics(limit: int = Query(default=10, ge=1, le=500)) -> dict:
    """Newest metric readings first."""
    metrics = get_recent_metrics(limit)
    return {"count": len(metrics), "metrics": metrics}


@router.post("/metrics/collect", status_code=201)
def collect_now() -> dict:
    """Take one REAL reading of this computer and save it."""
    return collect_and_store()


@router.post("/metrics", status_code=201)
def add_metric(metric: MetricCreate) -> dict:
    """Save a reading sent by the caller (labelled simulated by default)."""
    application_id = get_or_create_application(metric.application_name)
    reading_time = metric.timestamp or datetime.now(timezone.utc)
    timestamp = reading_time.isoformat()
    metric_id = save_metric(
        application_id=application_id,
        timestamp=timestamp,
        cpu_percent=metric.cpu_percent,
        memory_percent=metric.memory_percent,
        data_source=metric.data_source,
    )
    return {"id": metric_id, "timestamp": timestamp, "data_source": metric.data_source}