# Run the local release

Extract the ZIP and open PowerShell in the extracted `agentflow-ai-0.1.0` directory. Python 3.11 or newer is required. The archive includes the built web console, so Node.js is only needed to rebuild the frontend.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ in your browser. The example configuration enables the offline demonstration. Generate a plan and approve it to produce a brief.

To use Groq, configure the local .env with your API key, an available model ID, and `DEMO_MODE=false`, then restart the backend. The first vector search may download the embedding model.

## Build an archive
From the source workspace, install the frontend dependencies and build it, then run the packaging script with Python.

```powershell
npm --prefix frontend ci
npm --prefix frontend run build
python scripts/package_release.py
```

The archive is written under `releases/`. It includes source, documentation, tests, the environment template, and the built console. Local environment files, databases, and installed dependencies are excluded.
