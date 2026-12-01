import random
import sys
from pathlib import Path
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from backend.app.database import get_connection, initialize_database

random.seed(23)
now = datetime.now(timezone.utc)
names = [
    ("customer_etl", "CRM API", "Snowflake.CUSTOMERS", "Customer Data", 60),
    ("orders_spark", "S3", "Snowflake.ORDERS", "Commerce Data", 90),
    ("finance_load", "S3", "Snowflake.FINANCE", "Finance Data", 120),
    ("inventory_sync", "ERP API", "S3.INVENTORY", "Platform Data", 45),
    ("events_stream", "Kafka", "S3.EVENTS", "Streaming Team", 30),
    ("product_dimensions", "Snowflake", "Snowflake.DIM_PRODUCT", "Analytics", 60),
]
error_types = ["timeout", "schema_drift", "data_quality", "resource_exhaustion", "missing_source"]
error_messages = {
    "timeout": "Task exceeded configured execution timeout while waiting for upstream response.",
    "schema_drift": "Incoming field 'customer_status' changed type from STRING to INTEGER.",
    "data_quality": "Null-rate validation exceeded the configured threshold for customer_id.",
    "resource_exhaustion": "Spark executor lost due to memory pressure during shuffle stage.",
    "missing_source": "Expected source partition was not found in the landing bucket.",
}

def main():
    initialize_database()
    with get_connection() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM pipelines").fetchone()[0]
        if existing:
            print("Demo data already exists. Delete data/dataops.db to regenerate it.")
            return

        for idx, (name, source, destination, owner, sla) in enumerate(names, start=1):
            pid = f"pipe-{idx:03d}"
            conn.execute(
                "INSERT INTO pipelines VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (pid, name, source, destination, owner, "Hourly", sla, now.isoformat())
            )

        run_counter = 0
        incident_counter = 0
        for idx in range(1, 7):
            pid = f"pipe-{idx:03d}"
            for day in range(30):
                for slot in range(2):
                    run_counter += 1
                    started = now - timedelta(days=day, hours=slot * 8)
                    failed = random.random() < 0.13
                    status = "FAILED" if failed else "SUCCESS"
                    duration = round(random.uniform(8, 140), 1)
                    records = random.randint(1000, 250000)
                    run_id = f"run-{run_counter:04d}"
                    etype = random.choice(error_types) if failed else None
                    message = error_messages[etype] if etype else None
                    conn.execute(
                        "INSERT INTO pipeline_runs VALUES (?, ?, ?, ?, ?, ?, ?)",
                        (run_id, pid, started.isoformat(), duration, status, records, message)
                    )
                    if failed:
                        incident_counter += 1
                        severity = random.choice(["LOW", "MEDIUM", "HIGH", "CRITICAL"])
                        status_inc = random.choice(["OPEN", "INVESTIGATING", "RESOLVED"])
                        iid = f"inc-{incident_counter:04d}"
                        conn.execute(
                            "INSERT INTO incidents VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (iid, pid, run_id, started.isoformat(), severity, status_inc, etype, message)
                        )
                        conn.execute(
                            "INSERT INTO pipeline_logs (run_id, timestamp, level, component, message) VALUES (?, ?, ?, ?, ?)",
                            (run_id, started.isoformat(), "ERROR", names[idx-1][0], message)
                        )
        conn.commit()
    print(f"Created {len(names)} pipelines, {run_counter} runs, and {incident_counter} incidents.")

if __name__ == "__main__":
    main()
