# AgentFlow AI

[![Build and test](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/ci.yml)

Autonomous Multi-Agent Workflow Automation Platform

## Overview
AgentFlow AI turns natural-language instructions into a proposed workflow, requests approval, and produces a structured brief from project notes.

## Problem and solution
Multi-step tasks require coordination across planning, context gathering, and reporting. AgentFlow provides a local web console and a bounded agent workflow with visible approval and persistent results.

## Features
- Submit an instruction and review a proposed plan.
- Approve or reject a workflow and inspect its structured result.
- Add project notes and retrieve relevant context.
- Browse workflow history stored in SQLite or Supabase PostgreSQL.
- Run an offline demonstration or use Groq for inference.

## Stack and architecture
React and Vite communicate with FastAPI. A LangGraph coordinator routes retrieval and summarization steps. Groq provides inference, SQLite or PostgreSQL stores workflows and notes, and FAISS searches Sentence Transformers embeddings. Pytest and GitHub Actions cover backend behavior and builds.

The planner proposes the supported steps, the coordinator enforces approval, the retrieval agent selects notes, and the result agent produces a brief with source IDs.

## Local setup
Use Python 3.11 or newer and Node.js with npm. From the project root in PowerShell run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[test]"
npm --prefix frontend install
Copy-Item .env.example .env
```

The example enables `DEMO_MODE=true` for a deterministic local demonstration. To use Groq, set `DEMO_MODE=false`, supply your own `GROQ_API_KEY`, and set `GROQ_MODEL` to a model available to your account. Keep .env local. The first vector search may download the Sentence Transformers embedding model.

Start the backend from the project root in one terminal

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in another terminal

```powershell
npm --prefix frontend run dev
```

Open the URL printed by Vite. Generate a plan for the prefilled instruction, then approve it to see the brief. Project notes can be added from the sidebar. API documentation is available at http://127.0.0.1:8000/docs.

## Further documentation
- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [Supabase setup and migration](docs/supabase.md)
- [Streamlit deployment](docs/streamlit.md)
- [Usage and troubleshooting](docs/usage.md)
- [Run and build the local release](docs/run-release.md)
- [Codex Challenge evidence](docs/evidence-pack/)

## Checks
```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm --prefix frontend run build
```

## Project status and roadmap
The local application is implemented. Backend tests, frontend builds, and GitHub Actions checks have passed. A live Groq workflow and the browser demo flow were also verified. The challenge stages are Understand, Plan, Build, Test, Review, Document, Ship, and Automate. Stage-specific evidence is in `docs/evidence-pack/`.

## Local data
SQLite data is created under `runtime-data/` by default. Set `DATABASE_URL` to use Supabase PostgreSQL instead. The vector index is rebuilt from stored notes during retrieval. The offline demo uses deterministic text ranking and does not call Groq or load an embedding model.

Run one backend process per local database. On startup, workflows left running by an interrupted process are marked failed so a new plan can be created.
