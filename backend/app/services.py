from typing import Optional
from backend.app.database import get_connection

def list_pipelines():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM pipelines ORDER BY name").fetchall()
        return [dict(row) for row in rows]

def get_pipeline_runs(pipeline_id: str):
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM pipeline_runs WHERE pipeline_id=? ORDER BY started_at DESC",
            (pipeline_id,)
        ).fetchall()
        return [dict(row) for row in rows]

def list_incidents(status: Optional[str] = None, severity: Optional[str] = None):
    query = "SELECT * FROM incidents WHERE 1=1"
    params = []
    if status:
        query += " AND lower(status)=lower(?)"
        params.append(status)
    if severity:
        query += " AND lower(severity)=lower(?)"
        params.append(severity)
    query += " ORDER BY created_at DESC"
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(query, params).fetchall()]

def get_incident(incident_id: str):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM incidents WHERE incident_id=?", (incident_id,)).fetchone()
        return dict(row) if row else None

def overview_metrics():
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM pipelines").fetchone()[0]
        runs = conn.execute("SELECT COUNT(*) FROM pipeline_runs").fetchone()[0]
        succeeded = conn.execute("SELECT COUNT(*) FROM pipeline_runs WHERE status='SUCCESS'").fetchone()[0]
        failed = conn.execute("SELECT COUNT(*) FROM pipeline_runs WHERE status='FAILED'").fetchone()[0]
        active = conn.execute("SELECT COUNT(*) FROM incidents WHERE lower(status)!='resolved'").fetchone()[0]
        rate = round((succeeded / runs) * 100, 1) if runs else 0.0
        return {
            "total_pipelines": total,
            "total_runs": runs,
            "successful_runs": succeeded,
            "failed_runs": failed,
            "success_rate_percent": rate,
            "active_incidents": active,
        }

def investigate_incident(incident_id: str):
    incident = get_incident(incident_id)
    if not incident:
        return None

    error_type = incident["error_type"].lower()
    message = incident["error_message"]
    mapping = {
        "timeout": (
            "Execution timeout",
            ["Inspect task duration and recent runtime changes.",
             "Check upstream service latency and resource saturation.",
             "Compare the latest run duration with the configured SLA."],
        ),
        "schema_drift": (
            "Possible source schema change",
            ["Compare the incoming schema with the expected contract.",
             "Inspect newly added, removed, or type-changed columns.",
             "Validate downstream transformations before replaying data."],
        ),
        "data_quality": (
            "Data quality validation failure",
            ["Review null, duplicate, and reconciliation thresholds.",
             "Identify the source partition or batch that failed validation.",
             "Confirm whether the source data is complete."],
        ),
        "resource_exhaustion": (
            "Possible compute resource exhaustion",
            ["Inspect executor or worker memory and CPU metrics.",
             "Review partition sizes, skew, and recent volume changes.",
             "Check cluster capacity and retry history."],
        ),
        "missing_source": (
            "Expected source data may be missing",
            ["Verify the expected object or partition exists.",
             "Check upstream delivery status and arrival-time expectations.",
             "Confirm the correct date partition and file naming convention."],
        ),
    }
    title, recommendations = mapping.get(
        error_type,
        ("Unclassified pipeline failure",
         ["Inspect the full error logs and recent deployment changes.",
          "Check upstream dependencies and data availability.",
          "Compare this run with the last successful run."])
    )
    return {
        "incident_id": incident_id,
        "classification": title,
        "likely_cause": f"Investigation hypothesis based on error category '{incident['error_type']}'.",
        "evidence": [message],
        "recommendations": recommendations,
        "confidence": "Low-to-medium: rule-based starter analysis; validate against logs and runbooks.",
        "automation_status": "No remediation executed. Human review required.",
    }
