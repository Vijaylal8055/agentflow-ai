# Plan

## Goal and scope
Deliver a single-user, locally runnable web application within the one-month challenge. The demonstration will turn a request to summarize a small set of project notes into an approved workflow and a structured brief with references to the supplied notes.

Use bundled sample notes and allow the user to submit text. Keep external actions, web browsing, accounts, billing, and autonomous changes to external systems outside the initial scope. These are planning decisions that can be revisited with the owner.

## Architecture
- React and Vite provide instruction entry, plan review, approval, results, and history.
- FastAPI exposes workflow and document endpoints and validates request and response data.
- LangGraph coordinates a bounded sequence of agent steps. Persist the plan before approval and resume execution only after explicit approval.
- Groq supplies inference through a small provider interface. Configure the model and API key through environment settings. Surface unavailable service and rate-limit errors clearly.
- SQLite stores workflows, plans, state transitions, results, and source notes.
- Sentence Transformers embeds notes for FAISS similarity search. Rebuild the local index from stored notes when needed so it can be recovered from SQLite. The embedding model may require an initial download.

## Agent responsibilities
- Planner converts the instruction into a short, validated list of steps for the supported demonstration.
- Coordinator routes steps and enforces the approval boundary and execution limits.
- Retrieval agent selects relevant stored notes and returns their identifiers and text.
- Result agent produces a structured brief with a summary, key points, and source references.

Keep agent inputs and outputs explicit. Limit execution to supported step types and a bounded number of steps. Treat supplied notes as content to summarize.

## Workflow lifecycle
1. Submit an instruction and create a workflow.
2. Generate and persist a proposed plan in the awaiting_approval state.
3. Let the user approve or reject the stored plan. Rejection ends the workflow without execution.
4. Run approved steps and record progress in running state.
5. Store the result and mark completed, or record a clear error and mark failed.

Proposed states are awaiting_approval, rejected, running, completed, and failed. Only awaiting_approval can be approved or rejected. Prevent repeated approval from starting duplicate execution.

## Proposed API and data
- POST /workflows creates a proposed plan from an instruction.
- GET /workflows and GET /workflows/{id} return history and details.
- POST /workflows/{id}/approve and POST /workflows/{id}/reject resolve approval.
- POST /documents and GET /documents manage the demo note collection.
- GET /health reports application availability.

Workflow records contain an ID, instruction, plan, state, timestamps, result, and optional error. Plans contain ordered steps with type and description. Results contain summary, key points, and source IDs. Documents contain an ID, title, and text.

## Implementation milestones
1. Establish backend configuration, data models, SQLite persistence, and API endpoints.
2. Add the inference interface, retrieval, and LangGraph workflow with approval handling.
3. Build the React interface for submission, approval, history, and results.
4. Exercise the sample workflow, refine error handling, and record build evidence.
5. Run automated tests, review behavior, document setup, prepare a runnable release, and add GitHub Actions checks in the remaining challenge stages.

## Test strategy
Use Pytest for unit tests of state transitions, plan validation, retrieval behavior, and provider error handling. Use integration tests with temporary SQLite databases and a fake inference provider to cover submission, rejection, approval, results, persistence, and duplicate approval. Check the frontend interaction flow during the build and test stages. Keep live Groq calls optional and separate from automated tests.

## Risks and decisions
- Free-tier limits or outages can interrupt inference. Use clear failure messages and deterministic test doubles.
- Embedding downloads and local index compatibility can affect first-run setup. Document the chosen model and rebuild procedure during implementation.
- Keep the initial execution synchronous and bounded for the local demo. Revisit background processing only if observed latency requires it.
- Exact dependency versions and model selection remain implementation decisions to verify during Build.

## Evidence status
This is a design proposal based on the project brief and Stage 1 findings. No application code, runtime behavior, or test results have been verified for this plan.
