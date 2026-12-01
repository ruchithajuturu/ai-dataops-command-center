-- Reference schema. The application initializes the equivalent SQLite schema
-- in backend/app/database.py.
CREATE TABLE pipelines (
    pipeline_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source TEXT NOT NULL,
    destination TEXT NOT NULL,
    owner TEXT NOT NULL,
    schedule TEXT NOT NULL,
    sla_minutes INTEGER NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE pipeline_runs (
    run_id TEXT PRIMARY KEY,
    pipeline_id TEXT NOT NULL REFERENCES pipelines(pipeline_id),
    started_at TEXT NOT NULL,
    duration_minutes REAL NOT NULL,
    status TEXT NOT NULL,
    records_processed INTEGER NOT NULL,
    error_message TEXT
);

CREATE TABLE incidents (
    incident_id TEXT PRIMARY KEY,
    pipeline_id TEXT NOT NULL REFERENCES pipelines(pipeline_id),
    run_id TEXT,
    created_at TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL,
    error_type TEXT NOT NULL,
    error_message TEXT NOT NULL
);
