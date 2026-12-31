# AgentFlow AI

[![Build and test](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/ci.yml)
[![Streamlit availability](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/streamlit-uptime.yml/badge.svg)](https://github.com/Vijaylal8055/agentflow-ai/actions/workflows/streamlit-uptime.yml)

AgentFlow AI turns a natural-language instruction into a proposed workflow, waits for approval, and produces a structured brief from project notes.

**Live demo** · [Open AgentFlow AI on Streamlit](https://agentflow-ai-agent.streamlit.app/)

## Quick start on the live app

1. Open **Project notes** to inspect the sample notes or add a sample note.
2. In **Workflows**, enter an instruction and select **Generate plan**.
3. Review the steps, then select **Approve and run** or **Reject**.
4. For a completed run, inspect the brief, key points, and sources. Select an earlier workflow from history to revisit it.

The public demo shares notes and workflow history with visitors. Use sample data only. With Groq enabled, instructions and selected notes are sent to Groq during the corresponding steps.

## How it works

Streamlit provides the hosted interface. The same workflow service also powers the React/Vite and FastAPI console. LangGraph coordinates retrieval and summarization after approval. PostgreSQL on Supabase stores the hosted demo's notes and workflows in the `agentflow_streamlit_demo` schema. The Streamlit interface uses lightweight text ranking. The separate FastAPI console can use FAISS and Sentence Transformers for retrieval.

Groq generates plans and briefs when an API key is configured. Without one, Streamlit uses deterministic demo inference. The default Groq model is `openai/gpt-oss-20b`. The interface shows which mode is configured.

## Deploy on Streamlit Community Cloud

1. Create a Supabase project and copy its PostgreSQL session-pooler connection string.
2. Create a Streamlit Community Cloud app from `Vijaylal8055/agentflow-ai`, branch `main`, file `streamlit_app.py`.
3. In **Advanced settings → Secrets**, enter the following TOML with your own values. Preserve these values in Streamlit settings when updating the app.

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres"
GROQ_API_KEY = "your_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

4. Deploy. The app creates its schema and tables and seeds sample notes on startup. Run a workflow and confirm its completed row in Supabase.

Keep real values in the deployment's secrets settings and local `.env` only. Without `DATABASE_URL`, the app uses SQLite, whose cloud storage may be temporary. See [Streamlit deployment](docs/streamlit.md) and [Supabase setup](docs/supabase.md).

## Run Streamlit locally

Install Python 3.11 or newer. These commands use Windows Command Prompt (CMD) from the project root.

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

The local default is SQLite and demo inference. To use Groq or Supabase locally, configure the corresponding variables in a local `.env` or Streamlit secrets file. Restart Streamlit after changing settings.

## Run the React and FastAPI console

Install Node.js and npm as well. In a fresh checkout, create the environment file, then install dependencies.

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[test]" -r requirements.txt
npm --prefix frontend ci
copy .env.example .env
```

The example enables offline demo mode. For Groq in FastAPI, set `DEMO_MODE=false`, `GROQ_API_KEY`, and `GROQ_MODEL` in your local `.env`. For PostgreSQL, set `DATABASE_URL`. The first vector search may download the embedding model.

Start the backend in one CMD window

```cmd
.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Start the frontend in another CMD window

```cmd
npm --prefix frontend run dev
```

Open the URL printed by Vite. API documentation is at [localhost:8000/docs](http://127.0.0.1:8000/docs).

## Verify and troubleshoot

- Run backend tests with `.venv\Scripts\python.exe -m pytest -q` and build the frontend with `npm --prefix frontend run build`.
- In Supabase Table Editor, select `agentflow_streamlit_demo` to view `documents` and `workflows`.
- Check the Groq Console usage timestamps and model after generating and approving a fresh workflow. A completed row alone does not identify the inference provider.
- If the app sleeps, open its URL and use Streamlit's wake-up prompt. The [scheduled availability check](.github/workflows/streamlit-uptime.yml) runs every six hours and cannot guarantee continuous uptime.
- For configuration errors, check the app's Streamlit Secrets and reboot after changes. For rate limits, wait before retrying.

## Documentation

- [End-to-end guide and PDF generation](docs/working-guide.md)
- [Architecture](docs/architecture.md)
- [API reference](docs/api.md)
- [Streamlit deployment](docs/streamlit.md)
- [Supabase setup and migration](docs/supabase.md)
- [Usage and troubleshooting](docs/usage.md)
- [Local release](docs/run-release.md)
- [Codex Challenge evidence](docs/evidence-pack/)

### Generate the PDF guide

Read the [AgentFlow AI working guide (PDF)](docs/agentflow-ai-working-guide.pdf) or edit the [Markdown source](docs/working-guide.md). From the project root, install the optional PDF dependency and render the guide.

```cmd
.venv\Scripts\python.exe -m pip install reportlab
.venv\Scripts\python.exe scripts\generate_guide.py
```

The PDF is written to `docs/agentflow-ai-working-guide.pdf`. Commit the updated PDF with its source when revising the guide.

## Project status

The supported workflow retrieves notes and produces a brief after approval. Execution is synchronous. The public demo has shared history and no per-user accounts. GitHub Actions runs tests and builds the frontend and release archive.
