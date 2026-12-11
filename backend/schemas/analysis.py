from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

IncidentStatus = Literal["Investigating", "Identified", "Resolved", "Reopened"]
Severity = Literal["Critical", "High", "Medium", "Low"]


class MetricsInput(BaseModel):
    cpu_percent: float | None = Field(default=None, ge=0, le=100)
    memory_percent: float | None = Field(default=None, ge=0, le=100)
    api_response_time_ms: float | None = Field(default=None, ge=0)
    db_response_time_ms: float | None = Field(default=None, ge=0)
    error_rate: float | None = Field(default=None, ge=0, le=100)
    db_connection_failures: int | None = Field(default=None, ge=0)


class LogInput(BaseModel):
    timestamp: datetime | None = None
    level: Literal["INFO", "WARNING", "ERROR"]
    service_name: str = "application"
    message: str = Field(min_length=1)


class AnalyzeRequest(BaseModel):
    application_name: str = Field(default="Local Computer", min_length=1)
    affected_service: str = Field(default="application", min_length=1)
    metrics: MetricsInput
    logs: list[LogInput] | None = None  # leave out to use the recent logs in the database
    is_simulated: bool = True  # data sent by hand is labelled simulated


class IncidentUpdate(BaseModel):
    status: IncidentStatus | None = None
    severity: Severity | None = None
    probable_cause: str | None = Field(default=None, min_length=1)