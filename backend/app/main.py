from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from backend.app.database import initialize_database
from backend.app import services
from backend.app.schemas import InvestigationRequest

app = FastAPI(
    title="AI DataOps Command Center API",
    description="Learning project API for data pipeline observability and incident investigation.",
    version="0.1.0",
)

@app.on_event("startup")
def startup():
    initialize_database()

@app.get("/health")
def health():
    return {"status": "ok", "service": "dataops-api"}

@app.get("/api/v1/metrics/overview")
def get_overview():
    return services.overview_metrics()

@app.get("/api/v1/pipelines")
def get_pipelines():
    return services.list_pipelines()

@app.get("/api/v1/pipelines/{pipeline_id}/runs")
def get_pipeline_runs(pipeline_id: str):
    return services.get_pipeline_runs(pipeline_id)

@app.get("/api/v1/incidents")
def get_incidents(
    status: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
):
    return services.list_incidents(status=status, severity=severity)

@app.get("/api/v1/incidents/{incident_id}")
def get_incident(incident_id: str):
    incident = services.get_incident(incident_id)
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return incident

@app.post("/api/v1/incidents/{incident_id}/investigate")
def investigate(incident_id: str, request: Optional[InvestigationRequest] = None):
    report = services.investigate_incident(incident_id)
    if not report:
        raise HTTPException(status_code=404, detail="Incident not found")
    if request and not request.include_recommendations:
        report["recommendations"] = []
    return report
