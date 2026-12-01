import os
import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(os.getenv("DATABASE_PATH", "data/dataops.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS pipelines (
    pipeline_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source TEXT NOT NULL,
    destination TEXT NOT NULL,
    owner TEXT NOT NULL,
    schedule TEXT NOT NULL,
    sla_minutes INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id TEXT PRIMARY KEY,
    pipeline_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    duration_minutes REAL NOT NULL,
    status TEXT NOT NULL,
    records_processed INTEGER NOT NULL,
    error_message TEXT,
    FOREIGN KEY(pipeline_id) REFERENCES pipelines(pipeline_id)
);
CREATE TABLE IF NOT EXISTS incidents (
    incident_id TEXT PRIMARY KEY,
    pipeline_id TEXT NOT NULL,
    run_id TEXT,
    created_at TEXT NOT NULL,
    severity TEXT NOT NULL,
    status TEXT NOT NULL,
    error_type TEXT NOT NULL,
    error_message TEXT NOT NULL,
    FOREIGN KEY(pipeline_id) REFERENCES pipelines(pipeline_id)
);
CREATE TABLE IF NOT EXISTS pipeline_logs (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    level TEXT NOT NULL,
    component TEXT NOT NULL,
    message TEXT NOT NULL
);
"""

def initialize_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)

@contextmanager
def get_connection():
    initialize_database()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
