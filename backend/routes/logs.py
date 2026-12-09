from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from backend.database.log_repository import get_recent_logs, save_log
from backend.database.repository import get_or_create_application

router = APIRouter(tags=["Logs"])


class LogCreate(BaseModel):
    application_name: str = Field(default="Local Computer", min_length=1)
    service_name: str = Field(min_length=1)
    level: Literal["INFO", "WARNING", "ERROR"]
    message: str = Field(min_length=1)
    incident_id: int | None = None
    timestamp: datetime | None = None
    is_simulated: bool = True  # logs sent by hand are labelled simulated


@router.get("/logs")
def list_logs(
    limit: int = Query(default=20, ge=1, le=500),
    level: Literal["INFO", "WARNING", "ERROR"] | None = None,
    service_name: str | None = None,
) -> dict:
    """Newest logs first. Optional filters: level, service_name."""
    logs = get_recent_logs(limit=limit, level=level, service_name=service_name)
    return {"count": len(logs), "logs": logs}


@router.post("/logs", status_code=201)
def add_log(log: LogCreate) -> dict:
    """Save one log message."""
    application_id = get_or_create_application(log.application_name)
    log_time = log.timestamp or datetime.now(timezone.utc)
    log_id = save_log(
        service_name=log.service_name,
        level=log.level,
        message=log.message,
        application_id=application_id,
        incident_id=log.incident_id,
        timestamp=log_time.isoformat(),
        is_simulated=log.is_simulated,
    )
    return {"id": log_id, "level": log.level, "is_simulated": log.is_simulated}