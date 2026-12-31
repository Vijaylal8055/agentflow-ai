# Understand

## Objective
Build a demonstrable platform that accepts natural-language instructions, proposes a workflow, coordinates specialized agents, executes approved work, and returns structured results.

## Intended users
The initial assumed user is an individual who wants to coordinate a multi-step task and review its outcome. This is a working assumption for scope, pending owner confirmation.

## Problem
Multi-step tasks require repeated coordination of planning, context gathering, execution, and reporting. The platform should make the workflow and its results visible to the user.

## Requirements from the brief
- Accept a natural-language instruction through a React web interface backed by FastAPI.
- Plan tasks and coordinate specialized agents using LangGraph.
- Require approval for workflows before execution.
- Use Groq Free Tier for inference without requiring a local LLM or paid API.
- Persist workflow records in SQLite and support vector search with FAISS and Sentence Transformers.
- Return structured results and provide automated tests with Pytest.
- Track development evidence across all eight Codex Challenge stages.

## Constraints
- Individual project with a one-month challenge window.
- Prefer free and open-source dependencies and simple, modular code.
- Keep API keys out of source control and use environment configuration.
- Handle API errors and rate limits.
- Do not publish or commit without the applicable owner approval.

## Proposed acceptance criteria
These criteria translate the brief into observable outcomes for later planning.
- A user can submit an instruction and inspect a proposed plan.
- Approved work is routed through specialized agents and yields a structured result.
- Workflow records can be retrieved after a restart.
- Retrieval can return relevant stored context.
- API failures are surfaced clearly without exposing credentials.
- Automated tests and setup instructions support a runnable demonstration.

## Scope boundaries and assumptions
The initial target is a single-user demonstration. Multi-user accounts, billing, and unrestricted external actions are outside the proposed initial scope. These boundaries are assumptions for review during Plan. The brief does not specify exact agent responsibilities, approval granularity, or the source of retrieval documents.

## Open decisions for Plan
- Select a representative demonstration task and sample documents.
- Define agent responsibilities, workflow states, and approval boundaries.
- Define result and persistence schemas.
- Decide how to test inference without depending on live API availability.

## Evidence
Source is the user-provided initial project brief and the initialized AGENTS.md and README.md. No application behavior or test results have been verified at this stage.
