# Supabase setup and migration

AgentFlow supports Supabase PostgreSQL through SQLAlchemy and psycopg. SQLite remains the default when `DATABASE_URL` is empty. FAISS retrieval continues to use notes from the configured database.

## Connect
1. Create or select a Supabase project.
2. In the project dashboard, open Connect and copy the PostgreSQL connection string. The session pooler is an option for networks without direct IPv6 connectivity.
3. Set `DATABASE_URL` in the local `.env` file to that connection string. Replace the password placeholder with the project database password. Keep the file local.
4. Start the backend using the README instructions. The application creates the `agentflow` schema and its tables and inserts the sample notes if missing.

The expected URL starts with `postgresql://` or `postgres://`. Use the host and other values from the dashboard. The database URL is independent of the Groq settings.

See [Supabase connection documentation](https://supabase.com/docs/guides/database/connecting-to-postgres) for connection options.

## Copy existing SQLite data
Stop the application and keep a backup of the source database. Set `DATABASE_URL` to the target PostgreSQL project, then run from the project root

```powershell
.\.venv\Scripts\python.exe -m backend.database.migrate_sqlite --source runtime-data/agentflow.sqlite3
```

The command copies notes and workflows with their IDs and timestamps. Identical records are skipped on repeat runs. A conflicting record stops the copy and rolls back that copy transaction. The source file is left unchanged. Start the application after migration.

## Return to SQLite
Clear `DATABASE_URL` and restart the backend. The app uses `DATABASE_PATH` or the default local file. Changes made in PostgreSQL are not copied back automatically.

## Testing and limits
Normal tests use temporary SQLite databases. To run the PostgreSQL integration test locally, set `TEST_DATABASE_URL` to a disposable PostgreSQL database and run Pytest. GitHub Actions runs this test against a temporary PostgreSQL service.

The application currently supports one backend process per database. A live Supabase project connection requires your project configuration.

The [PostgreSQL CI run](https://github.com/Vijaylal8055/agentflow-ai/actions/runs/52893952323) passed 12 tests, including PostgreSQL persistence and SQLite-to-PostgreSQL copying. This used a disposable PostgreSQL service. For the hosted Streamlit demo, select `agentflow_streamlit_demo` in the Supabase Table Editor to view saved notes and workflows.
