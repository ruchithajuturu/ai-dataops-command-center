from pydantic import BaseModel, Field
from typing import Optional

class Pipeline(BaseModel):
    pipeline_id: str
    name: str
    source: str
    destination: str
    owner: str
    schedule: str
    sla_minutes: int

class PipelineRun(BaseModel):
    run_id: str
    pipeline_id: str
    started_at: str
    duration_minutes: float
    status: str
    records_processed: int
    error_message: Optional[str] = None

class Incident(BaseModel):
    incident_id: str
    pipeline_id: str
    run_id: Optional[str] = None
    created_at: str
    severity: str
    status: str
    error_type: str
    error_message: str

class InvestigationRequest(BaseModel):
    include_recommendations: bool = True
