from fastapi import APIRouter, HTTPException, Query

from backend.database.incident_repository import get_incident, list_incidents, update_incident
from backend.database.timeline_repository import get_timeline
from backend.schemas.analysis import IncidentStatus, IncidentUpdate

router = APIRouter(tags=["Incidents"])


@router.get("/incidents")
def list_all_incidents(
    status: IncidentStatus | None = None,
    limit: int = Query(default=20, ge=1, le=200),
) -> dict:
    """Newest incidents first. Optional filter: status."""
    incidents = list_incidents(status=status, limit=limit)
    return {"count": len(incidents), "incidents": incidents}


@router.get("/incidents/{incident_id}")
def read_incident(incident_id: int) -> dict:
    """One incident with its root cause and recommendations."""
    incident = get_incident(incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.get("/incidents/{incident_id}/timeline")
def read_timeline(incident_id: int) -> dict:
    """The events of one incident in time order."""
    if get_incident(incident_id) is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    events = get_timeline(incident_id)
    return {"incident_id": incident_id, "count": len(events), "timeline": events}


@router.patch("/incidents/{incident_id}")
def change_incident(incident_id: int, update: IncidentUpdate) -> dict:
    """Change the status, severity or probable cause of an incident."""
    incident = update_incident(
        incident_id,
        status=update.status,
        severity=update.severity,
        probable_cause=update.probable_cause,
    )
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident


@router.get("/recommendations/{incident_id}")
def read_recommendations(incident_id: int) -> dict:
    """The troubleshooting steps of one incident."""
    incident = get_incident(incident_id)
    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")
    return {
        "incident_id": incident_id,
        "probable_cause": incident["probable_cause"],
        "recommendations": incident["recommendations"],
    }