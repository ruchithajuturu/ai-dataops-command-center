# Architecture notes

## Current implementation

- Streamlit is the presentation layer.
- FastAPI exposes read-only monitoring and investigation endpoints.
- SQLite stores synthetic pipeline metadata, run history, incidents, and selected logs.
- The investigation service maps known error categories to explicit troubleshooting hypotheses.
- Pytest validates health, pipeline listing, incident investigation, and 404 behavior.

## Planned AI architecture

```text
Incident event
  -> FastAPI validation and persistence
  -> LangGraph orchestration
       -> log summarizer
       -> dependency impact analyzer
       -> runbook retriever (RAG)
       -> structured report generator
  -> human review in dashboard
```

## Next design decisions

1. Add an event ingestion endpoint with idempotency keys.
2. Add a runbook table and document ingestion pipeline.
3. Add vector retrieval and source references.
4. Add LangGraph state, retries, and bounded tool execution.
5. Add evaluation datasets and offline quality metrics.
6. Add auth, secrets management, and audit events before any real integration.
