import os
from pathlib import Path
from fastapi.testclient import TestClient

# Use an isolated test database before importing the application.
os.environ["DATABASE_PATH"] = "data/test_dataops.db"
Path("data/test_dataops.db").unlink(missing_ok=True)

from backend.app.main import app
from backend.app.database import get_connection, initialize_database

def setup_module():
    initialize_database()
    with get_connection() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO pipelines VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ("pipe-test", "test_pipeline", "S3", "Snowflake.TEST", "QA", "Daily", 60, "2026-01-01T00:00:00Z")
        )
        conn.execute(
            "INSERT OR REPLACE INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            ("inc-test", "pipe-test", "run-test", "2026-01-01T00:00:00Z", "HIGH", "OPEN", "timeout", "Task timed out.")
        )
        conn.commit()

def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"

def test_list_pipelines():
    with TestClient(app) as client:
        response = client.get("/api/v1/pipelines")
        assert response.status_code == 200
        assert any(p["pipeline_id"] == "pipe-test" for p in response.json())

def test_investigation_returns_hypothesis_and_safety_note():
    with TestClient(app) as client:
        response = client.post("/api/v1/incidents/inc-test/investigate", json={})
        assert response.status_code == 200
        body = response.json()
        assert body["evidence"]
        assert "Human review required" in body["automation_status"]

def test_unknown_incident_returns_404():
    with TestClient(app) as client:
        response = client.get("/api/v1/incidents/not-found")
        assert response.status_code == 404
