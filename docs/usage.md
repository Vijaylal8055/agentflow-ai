# Usage and troubleshooting

## Run a demonstration
1. Follow the setup and startup commands in the [README](../README.md).
2. Open the Vite URL and enter an instruction in the workflow console.
3. Generate a plan and inspect its steps.
4. Approve and run the plan, or reject it.
5. View the brief and its source notes. Select a previous workflow from the sidebar to revisit it.

Use Project notes to add text for retrieval. Sample notes are inserted automatically when the backend starts.

## Choose inference mode
The example environment file enables demo mode. Demo mode uses deterministic text ranking and summaries. For Groq inference, set `DEMO_MODE=false`, `GROQ_API_KEY`, and `GROQ_MODEL` in the local .env file. Choose a model available to your Groq account. Restart the backend after changing settings.

The first vector search can download the configured embedding model. Subsequent use can reuse the model cache.

## Troubleshooting
- If the console cannot reach the backend, confirm the FastAPI process is running on port 8000 and start Vite from the frontend project through the README command.
- If plan generation reports a configuration error, check the local inference settings and restart the backend.
- If Groq reports a rate limit, wait before retrying.
- If vector retrieval fails, check whether the embedding model can be loaded and downloaded.
- If a workflow failed after a restart, generate a new plan to retry.

## Local data
The default database is `runtime-data/agentflow.sqlite3`. Use the `DATABASE_PATH` environment setting to select another location. Keep a copy of the database if you need to retain local history.
