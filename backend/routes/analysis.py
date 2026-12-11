from datetime import datetime, timezone

from fastapi import APIRouter, Response

from backend.schemas.analysis import AnalyzeRequest
from backend.services.analysis_service import run_analysis

router = APIRouter(tags=["Analysis"])


@router.post("/analyze")
def analyze_metrics(request: AnalyzeRequest, response: Response) -> dict:
    """Detect an anomaly, find the probable root cause and create an incident."""
    logs = None
    if request.logs is not None:
        logs = [
            {
                "timestamp": (log.timestamp or datetime.now(timezone.utc)).isoformat(),
                "level": log.level,
                "service_name": log.service_name,
                "message": log.message,
            }
            for log in request.logs
        ]
    result = run_analysis(
        metrics=request.metrics.model_dump(),
        logs=logs,
        application_name=request.application_name,
        affected_service=request.affected_service,
        is_simulated=request.is_simulated,
    )
    response.status_code = 201 if result["incident_id"] else 200
    return result