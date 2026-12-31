# Build log

## Implemented
- FastAPI endpoints for workflow creation, history, approval, rejection, and project notes.
- SQLite persistence for notes, plans, states, and results.
- LangGraph coordination of bounded retrieval and summarization steps.
- Groq inference adapter with configurable model and API key.
- Sentence Transformers embeddings and FAISS retrieval, rebuilt from stored notes.
- React and Vite console for instructions, approvals, results, history, and notes.
- Explicit offline demo mode with deterministic inference and retrieval.
- Initial unit and integration tests and local setup instructions.

## Verification performed
- Editable installation with test dependencies completed successfully in the workspace virtual environment.
- `python -m pytest -q` using the workspace virtual environment returned 5 passed.
- `npm --prefix frontend run build` completed successfully.
- A local Uvicorn HTTP smoke check returned healthy status and moved a demo workflow from awaiting approval to completed.
- An actual Sentence Transformers model and FAISS search returned the launch note before the budget note for the query "release date".
- The model download produced a Windows cache symlink warning and a model loading report. Retrieval completed.

## Limits
Live Groq inference was not tested because no API key and model were supplied. The frontend was built successfully, but interactive browser testing remains for the Test stage. The local embedding model cache used for verification is under the ignored runtime-data directory.

## Decisions
The initial workflow supports project-note briefs with two steps. Execution is synchronous and bounded. Demo mode uses text ranking and deterministic summaries and is explicitly labeled in the interface.

No commit or remote was created.
