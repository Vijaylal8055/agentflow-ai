# Architecture

## Components
The React console submits instructions and displays workflow state, proposed steps, notes, and results. Vite serves the development UI and proxies API requests to FastAPI.

FastAPI validates requests and calls the workflow service. The service obtains a plan from the inference adapter and stores it in SQLite or PostgreSQL with the awaiting_approval state.

On approval, LangGraph runs the coordinator, retrieval, and summarization nodes. The service saves the result or failure to the configured database. Rejection ends the workflow without running those nodes.

```text
React console -> FastAPI -> Workflow service -> SQLite / Supabase PostgreSQL
                                  |
                           LangGraph workflow
                           coordinate -> retrieve -> summarize
                                            |           |
                                      FAISS index    Groq adapter
                                      embeddings
```

In demo mode, deterministic implementations replace Groq and vector retrieval. In Groq mode, Sentence Transformers creates embeddings and FAISS ranks stored notes. The index is rebuilt from database notes during retrieval.

## State transitions
- New plans enter awaiting_approval.
- Approval moves a plan to running, then completed or failed.
- Rejection moves a plan to rejected.
- Repeated approval or rejection returns a conflict.
- Startup marks interrupted running workflows failed.

## Boundaries
The application targets one user and one backend process per database, including PostgreSQL. Startup marks interrupted runs failed. Execution is synchronous and limited to retrieving notes and producing a brief. The service has no multi-user account system.

## Source layout
- `backend/agents/` contains inference, retrieval, and graph nodes.
- `backend/core/` contains configuration, data models, and workflow coordination.
- `backend/database/` contains SQLAlchemy persistence and the SQLite migration command.
- `backend/api/` exposes HTTP endpoints.
- `frontend/src/` contains the React console.
- `tests/unit/` and `tests/integration/` contain backend tests.
