# AgentFlow AI

End-to-end working guide

## 01 / Start here

AgentFlow AI accepts a task instruction, proposes a two-step plan, waits for approval, and produces a brief from project notes. The hosted Streamlit interface is the quickest way to try the workflow.

### Open the live demo

[AgentFlow AI on Streamlit](https://agentflow-ai-agent.streamlit.app/)

1. Open Project notes to see the sample launch, progress, and risk notes.
2. Open Workflows and enter an instruction such as "Summarize the project launch notes, progress, and risks into a brief."
3. Select Generate plan and review the retrieve and summarize steps.
4. Select Approve and run. The status should become Completed and a structured brief should appear.

### What to expect

The page shows the storage and inference modes in use. Supabase provides persistent PostgreSQL storage when configured. Groq can generate plans and briefs. The app falls back to SQLite and demo inference when the corresponding settings are absent.

### Shared demo

Notes and workflow history are visible to other visitors. Use sample data only. With Groq enabled, the instruction is sent when generating a plan. Approval sends the instruction and selected notes to Groq.

<!-- pagebreak -->

# Cloud setup

## 02 / Connect and deploy

### Prepare Supabase

Create or open a Supabase project. In Connect, choose the PostgreSQL session pooler connection string. Replace its password placeholder with the database password. If the password contains URL-reserved characters, percent-encode those characters in the URL.

The app creates the `agentflow_streamlit_demo` schema, its `documents` and `workflows` tables, and sample notes on startup. The database account needs permission to create these objects.

### Configure Streamlit

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
2. Create an app from `Vijaylal8055/agentflow-ai`, branch `main`, with entry point `streamlit_app.py`.
3. Open Advanced settings, select Python 3.12, and enter the following in Secrets using your own values.

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres"
GROQ_API_KEY = "your_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

4. Save and deploy. For an existing app, update its settings and reboot if needed.

Keep actual values in Streamlit Secrets or a local environment file. The model ID is a name you select from Groq's supported models. The app defaults to the model above if the setting is omitted.

<!-- pagebreak -->

# Verify a run

## 03 / Follow the data

### Check the interface

Look for "Storage: Supabase PostgreSQL" and "Live Groq inference is enabled." These labels indicate the configuration selected by the app. Generate a new plan, approve it, and inspect the brief and its source notes.

### Check persistence

In Supabase Table Editor, choose the `agentflow_streamlit_demo` schema. Open `workflows` to find the new row. The `documents` table contains the project notes. Alternatively, run this query in SQL Editor.

```sql
SELECT id, instruction, state, created_at
FROM agentflow_streamlit_demo.workflows
ORDER BY created_at DESC
LIMIT 10;
```

A completed row with a result confirms that the workflow was saved. A failed row may include an error message. Rejecting a plan changes its state to rejected.

### Check Groq usage

Open [Groq Console](https://console.groq.com/) and compare usage timestamps and the model with the new run. A normal live run makes one request for planning and one for summarization. Retries can add requests.

New briefs record the inference provider and requested model in the result. Older rows may lack these fields. Compare console usage for independent confirmation. Without a Groq key, the app uses deterministic demo inference.

<!-- pagebreak -->

# Run locally

## 04 / Windows Command Prompt

### Streamlit

Install Python 3.11 or newer. Open CMD in the project folder and run the commands below. Replace the directory with your checkout path.

```cmd
cd /d "F:\AgentFlow AI"
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Open the URL printed in the terminal. With no database URL or Groq key configured, the app uses local SQLite and demo inference. For live services, set `DATABASE_URL`, `GROQ_API_KEY`, and `GROQ_MODEL` in a local `.env` file or Streamlit secrets. Restart after changes.

### React and FastAPI

For the separate web console, install Node.js and npm. In a fresh checkout, create the environment file and install the full dependencies.

```cmd
.venv\Scripts\python.exe -m pip install -e ".[test]" -r requirements.txt
npm --prefix frontend ci
copy .env.example .env
```

The example enables offline demo mode. Start the backend in one CMD window and the frontend in another.

```cmd
.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000
npm --prefix frontend run dev
```

Open the Vite URL. The FastAPI documentation is at `http://127.0.0.1:8000/docs`. For live FastAPI inference, set `DEMO_MODE=false` and the Groq settings in `.env`. The first vector search may download an embedding model.

<!-- pagebreak -->

# Operations

## 05 / Troubleshooting and checks

### Common issues

**Tables seem missing** - Select `agentflow_streamlit_demo` in the Supabase schema dropdown. The default public schema does not contain these tables.

**Database cannot be opened** - Check the connection string in Streamlit Secrets and confirm the Supabase project is available. Reboot after updating settings.

**Demo inference appears** - Check that `GROQ_API_KEY` is set in Streamlit Secrets. Confirm the model ID is available to your Groq account. Restart the app and generate a fresh plan.

**Groq rate limit** - Wait before retrying. If a run failed, generate a new plan and approve it when the service is available.

**App is sleeping** - Open the Streamlit URL and select the wake-up prompt if shown. The GitHub Actions availability workflow visits the page every six hours. It cannot guarantee continuous uptime or verify workflow execution.

### Run project checks

```cmd
.venv\Scripts\python.exe -m pytest -q
npm --prefix frontend run build
```

The full test setup needs the dependencies from the React and FastAPI section. GitHub Actions also runs tests against a temporary PostgreSQL service.

### Further reading

[Architecture](https://github.com/Vijaylal8055/agentflow-ai/blob/main/docs/architecture.md) · [API reference](https://github.com/Vijaylal8055/agentflow-ai/blob/main/docs/api.md) · [Supabase setup](https://github.com/Vijaylal8055/agentflow-ai/blob/main/docs/supabase.md)
