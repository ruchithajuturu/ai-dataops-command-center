# AI DataOps Command Center

An AI-powered DataOps platform designed to monitor data pipelines, detect incidents, investigate failures, and support data engineering operations.

\<details> \</details>

## 🚀 Live Demo

**Live Dashboard:** [AI DataOps Command Center](https://ai-dataops-command-center-dashboard.streamlit.app/)

**Backend API:** [FastAPI Documentation](https://ai-dataops-command-center.onrender.com/docs)

**GitHub Repository:** [Source Code](https://github.com/ruchithajuturu/ai-dataops-command-center)

Explore the live dashboard to monitor data pipelines, track execution metrics, review incidents, and investigate pipeline failures.

## Project Overview

The AI DataOps Command Center combines data engineering, backend development, observability, and AI-assisted incident investigation in one platform.

## Current Features

- FastAPI backend for pipeline and incident management.
- SQLite database for pipeline runs, incidents, and logs.
- Pipeline monitoring and operational metrics.
- Rule-based incident investigation.
- Streamlit dashboard for operational visibility.
- Synthetic data generation for testing.
- Pytest API tests.
- Docker and Docker Compose configuration.
- GitHub Actions CI workflow.

## Technology Stack

- Python
- FastAPI
- Streamlit
- SQLite
- Pandas
- Pytest
- Docker
- GitHub Actions

## Project Structure

```text
backend/       API, database, schemas, and services
dashboard/     Streamlit dashboard
scripts/       Data generation and setup scripts
tests/         API tests
sql/           Database schema
docs/          Architecture and project documentation
.github/       CI workflow
```

## Getting Started

1. Clone the repository.
2. Install dependencies using `pip install -r requirements.txt`.
3. Generate sample data using `python scripts/generate_data.py`.
4. Start the API using `uvicorn backend.app.main:app --reload`.
5. Start the dashboard using `streamlit run dashboard/app.py`.

## Roadmap

- LLM-powered incident investigation.
- Retrieval-Augmented Generation (RAG).
- Vector database integration.
- Agentic workflows using LangGraph.
- Human-approved remediation workflows.
- Advanced monitoring and evaluation.

## Project Status

Starter implementation. AI/LLM and agentic capabilities are planned enhancements and are not yet implemented.

---

Built as a hands-on portfolio project demonstrating Data Engineering, AI Engineering, and Forward Deployed Engineering skills.
