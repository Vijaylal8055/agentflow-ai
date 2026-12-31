# Streamlit Community Cloud demo

The Streamlit entry point provides a public demo interface to the existing AgentFlow workflow service. It uses deterministic demo inference and keeps its data in the separate `agentflow_streamlit_demo` PostgreSQL schema when a connection is configured.

## Local run

```cmd
cd /d "F:\AgentFlow AI"
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Without a database URL, the demo uses the configured local SQLite file. Cloud SQLite storage can be temporary.

## Deploy

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and create an app from `Vijaylal8055/agentflow-ai`, branch `main`, entry point `streamlit_app.py`.
2. In the app's advanced settings, add `DATABASE_URL` as a TOML secret using the PostgreSQL connection string from your Supabase project.
3. Deploy and open the generated Streamlit URL.

Example secret format, with a placeholder

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres"
```

The demo shares notes and workflow history with visitors. Use sample data only. The React and FastAPI interface remains available separately.

## Live Groq inference

Add the following entries to the existing Streamlit Cloud Secrets alongside `DATABASE_URL`.

```toml
GROQ_API_KEY = "your_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

The model defaults to `openai/gpt-oss-20b` when omitted. Generating a plan sends the instruction to Groq. Approving a workflow sends the selected notes and instruction. Without a key, the app uses deterministic demo inference. Retrieval in the Streamlit interface uses the lightweight demo retriever.
