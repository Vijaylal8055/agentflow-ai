# Streamlit deployment

The Streamlit interface uses the existing workflow service, lightweight text retrieval, and either Groq or deterministic demo inference. The hosted demo stores data in the separate `agentflow_streamlit_demo` PostgreSQL schema when `DATABASE_URL` is configured.

## Deploy

1. Open [Streamlit Community Cloud](https://share.streamlit.io/) and create an app from `Vijaylal8055/agentflow-ai`, branch `main`, entry point `streamlit_app.py`.
2. In **Advanced settings → Secrets**, enter your actual values in TOML format.

```toml
DATABASE_URL = "postgresql://USER:PASSWORD@HOST:5432/postgres"
GROQ_API_KEY = "your_groq_api_key"
GROQ_MODEL = "openai/gpt-oss-20b"
```

3. Deploy. For an existing app, update **Settings → Secrets**, save, and reboot if needed.
4. Check the interface for **Storage: Supabase PostgreSQL** and **Live Groq inference is enabled**.

The model defaults to `openai/gpt-oss-20b` if omitted. Without a key the app uses demo inference. Without a database URL it uses SQLite, which may be temporary in the cloud.

## Verify a workflow

Generate a plan, approve it, and inspect the brief. In Supabase Table Editor select `agentflow_streamlit_demo` to view `documents` and `workflows`. New brief results include the provider and requested model. Older rows may lack these fields. Compare the run time with Groq Console usage to verify live calls.

The app shares notes and workflow history with visitors. Use sample data only. Generating a plan sends the instruction to Groq. Approval sends the instruction and selected notes.

## Run locally

```cmd
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run streamlit_app.py
```

Run these commands from the project root in Windows CMD. Local settings can be supplied through `.env` or Streamlit secrets. Restart after changing settings.

## Availability

The GitHub Actions availability workflow visits the app every six hours. It checks the page response and cannot guarantee that Community Cloud will remain awake. If sleeping, open the app and select the wake-up prompt.
