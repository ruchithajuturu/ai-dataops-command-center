# AI DataOps Command Center

A DataOps monitoring and incident investigation platform built to help data engineering teams monitor pipeline health, review execution history, and investigate failures. The project combines a Streamlit dashboard, FastAPI backend, SQLite storage, rule-based investigation, and a locally verified Gemini-powered investigation API.

## 🚀 Live Demo & Project Links

### Your live dashboard

**Streamlit application**

[Open AI DataOps Command Center](https://ai-dataops-command-center-dashboard.streamlit.app/)

### GitHub repository

**Source code and project documentation**

[View project on GitHub](https://github.com/ruchithajuturu/ai-dataops-command-center)

### FastAPI backend

**Deployed API**

- [Open API health endpoint](https://ai-dataops-command-center.onrender.com/health)
- [Explore interactive API documentation](https://ai-dataops-command-center.onrender.com/docs)

## Dashboard connection troubleshooting

The Streamlit dashboard calls the hosted FastAPI backend to load its metrics, pipelines, and incidents. The current dashboard code uses a 5-second request timeout. If the API does not respond within that period, the dashboard displays a connection error such as `Read timed out (read timeout=5)`.

When this happens:

1. Open the [API health endpoint](https://ai-dataops-command-center.onrender.com/health) in a new browser tab.
2. Wait for the Render service to wake if it has been idle, then refresh the health endpoint.
3. Once the health endpoint responds, return to the dashboard and click **Refresh dashboard** or reload the page.
4. If the health endpoint continues to fail, check the Render service status and deployment logs.
5. Confirm the Streamlit app's `API_BASE_URL` secret is set to `https://ai-dataops-command-center.onrender.com` (without an extra path).

A timeout means the dashboard did not receive an API response within its configured wait period; it does not by itself prove that the Streamlit application is broken. Render's free service may take time to wake after inactivity. If timeouts continue after the service wakes, the API request timeout and backend performance should be reviewed.

> **Deployment note:** The Gemini investigation endpoint has been implemented and tested locally. Confirm that the latest backend code has been deployed to Render before expecting `POST /api/v1/incidents/{incident_id}/investigate/ai` to appear in the hosted API documentation.

## Project Overview

The AI DataOps Command Center brings pipeline monitoring and incident investigation into one operational interface. It is designed as a hands-on portfolio project demonstrating data engineering, Python backend development, observability, API design, and applied LLM integration.

## Current Features

- FastAPI endpoints for pipeline, run, metrics, and incident information.
- SQLite database for pipeline metadata, pipeline runs, incidents, and pipeline logs.
- Streamlit dashboard with Overview, Pipeline Monitor, Incident Center, and AI Investigation navigation.
- Pipeline monitoring and operational metrics.
- Rule-based incident investigation with recommendations.
- Gemini-powered investigation API implemented and verified locally.
- Evidence retrieval for an investigation: incident details, pipeline metadata, associated run, run logs, and similar historical incidents.
- Prompt instructions that distinguish observed facts from hypotheses and request citations using database identifiers.
- Rule-based fallback when the Gemini call fails.
- Synthetic data generation for development and testing.
- Pytest API tests (latest local run: 7 passed).
- Docker and Docker Compose configuration.
- GitHub Actions CI workflow.

> **Implementation status:** The Gemini-powered API endpoint and its tests have been verified locally. The hosted API documentation screenshot currently shows the original rule-based investigation endpoint, so confirm the latest backend deployment before presenting the Gemini endpoint as available in the hosted environment. The Streamlit page is not yet connected to the new Gemini endpoint. Human-approved remediation is a planned next milestone; no remediation is executed by the current investigation workflow.

## Technology Stack

- Python
- FastAPI
- Streamlit
- SQLite
- Pandas
- Gemini API
- Requests
- Pytest
- Docker
- GitHub Actions
- Render
- Streamlit Community Cloud

## Architecture & Investigation Flow

1. An engineer views pipeline health, run history, and incidents in the Streamlit dashboard.
2. The dashboard uses FastAPI endpoints to retrieve operational data.
3. The FastAPI service layer queries SQLite for pipeline, run, incident, and log records.
4. For an AI investigation, the API retrieves the target incident, its pipeline and run, associated logs, and similar incidents.
5. The service builds an evidence-grounded prompt and sends it to the Gemini API.
6. The API returns the generated analysis and evidence. If the Gemini request fails, the existing rule-based investigation is used as a fallback.
7. An engineer reviews the findings. Remediation approval and execution are future work; the current workflow does not execute remediation.

The current similar-incident retrieval uses SQL filters based on error type and pipeline. It is a basic retrieval-augmented workflow, not yet embedding-based semantic search or vector-database RAG.

## API Endpoints

- `GET /health` — service health check.
- `GET /api/v1/metrics/overview` — operational overview metrics.
- `GET /api/v1/pipelines` — list pipelines.
- `GET /api/v1/pipelines/{pipeline_id}/runs` — list runs for a pipeline.
- `GET /api/v1/incidents` — list incidents, with optional status and severity filters.
- `GET /api/v1/incidents/{incident_id}` — retrieve one incident.
- `POST /api/v1/incidents/{incident_id}/investigate` — rule-based investigation.
- `POST /api/v1/incidents/{incident_id}/investigate/ai` — Gemini-powered investigation (implemented and locally verified; hosted deployment pending verification).

## Project Structure

```text
backend/       API, database, schemas, configuration, and services
dashboard/     Streamlit dashboard
scripts/       Data generation and setup scripts
tests/         API tests
sql/           Database schema
docs/          Architecture and project documentation
.github/       CI workflow
```

## Getting Started

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Configure `GEMINI_API_KEY` in a local `.env` file if using the Gemini integration. Never commit `.env` or expose the API key.
5. Generate sample data using `python scripts/generate_data.py`.
6. Start the API using `uvicorn backend.app.main:app --reload`.
7. Start the dashboard using `streamlit run dashboard/app.py`.

## Roadmap

- Connect the Gemini investigation endpoint to the Streamlit AI Investigation page.
- Improve log context and historical incident retrieval.
- Add embedding-based semantic retrieval and evaluate vector database options.
- Add a human review and approval workflow with an audit trail before any remediation action.
- Add LLM evaluation, monitoring, and production safeguards.
- Improve deployment reliability, observability, and error handling.

## Project Status

The monitoring dashboard, FastAPI backend, SQLite data layer, rule-based investigation, and local Gemini investigation API are implemented. The latest local API test run reported **7 passed**. The hosted backend's current version and dashboard connectivity should be checked before a live demonstration. Dashboard integration for the Gemini endpoint and human-approved remediation remain planned enhancements.

---

Built as a hands-on portfolio project demonstrating Data Engineering, Applied AI Engineering, and Forward Deployed Engineering skills.
