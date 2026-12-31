# Deployment and follow-up verification

## Published application

- Repository [Vijaylal8055/agentflow-ai](https://github.com/Vijaylal8055/agentflow-ai)
- [Streamlit demo](https://agentflow-ai-agent.streamlit.app/)
- Commit `caef3cf` added the Streamlit entry point and PostgreSQL demo schema.
- Commit `3ae3d6a` enabled Groq inference when configured in Streamlit Secrets.
- Commit `d70c917` added the scheduled availability workflow.
- The working guide PDF is included under `docs/`.

## Observed checks

- A public HTTP request with cookies returned HTTP 200 for the Streamlit page. This checks the page response and does not execute a workflow.
- The user provided Supabase query results showing `documents` and `workflows` in `agentflow_streamlit_demo`, plus completed workflow rows with stored results.
- A user-provided screenshot showed the Supabase storage label and the live Groq configuration banner. These labels indicate configuration, not a successful API call.
- The user reported 13 API calls in Groq Console. The total alone does not establish which workflow or model produced those calls.
- One later exported workflow had the exact demo plan descriptions and note text. Its provider cannot be established from the row. Workflow records do not currently store provider or model identifiers.
- Local Pytest after the Groq integration returned 14 passed and 1 skipped. Groq integration tests used mocked responses. The [integration CI run](https://github.com/Vijaylal8055/agentflow-ai/actions/runs/52957030080) passed.
- The [first availability workflow run](https://github.com/Vijaylal8055/agentflow-ai/actions/runs/52961047365) passed. It checks the page response every six hours and cannot guarantee continuous uptime.

## Reproduce the live check

Generate and approve a fresh sample workflow in Streamlit. Check the saved row in the Supabase schema and compare its time with Groq Console usage and model information. A completed row alone cannot establish live inference provenance.
