# AgentFlow AI

## Purpose
Build an autonomous multi-agent workflow automation platform that accepts natural-language instructions, plans tasks, coordinates specialized agents, executes approved workflows, and delivers structured results.

## Stack
React and Vite, Python and FastAPI, Groq API Free Tier, LangGraph, SQLite or Supabase PostgreSQL, FAISS, Sentence Transformers, Pytest, Git, GitHub, and GitHub Actions. Prefer free and open-source dependencies. Do not require local LLMs or paid services.

## Architecture and coding standards
- Keep backend modules focused on agents, API, core logic, and database responsibilities.
- Separate frontend presentation from backend orchestration and persistence.
- Use clear names, small functions, type annotations where useful, and consistent formatting.
- Validate inputs at boundaries and handle API errors and rate limits gracefully.
- Keep workflows modular and require approval for actions that need it.
- Avoid unnecessary complexity and dependencies.

## Configuration and security
- Never hardcode API keys or commit secrets or .env files.
- Use .env.example for configuration templates and environment variables for runtime values.
- Keep sensitive values out of logs and examples.

## Testing
- Write tests for important functionality, including failure paths.
- Use Pytest for backend tests and keep unit and integration tests separate.
- Run relevant tests and report actual results. Never claim tests passed without executing them.

## Documentation
- Keep setup instructions, architecture, and feature status current.
- Record significant prompts, decisions, changes, tests, and reviews in the evidence pack.
- Record only verifiable evidence. Never invent transcripts, model names, thinking effort, token counts, timestamps, test results, commits, or capabilities.

## Git
- Use descriptive commits once implementation begins.
- Do not commit secrets, local databases, generated files, or environment files.
- Review changes before committing. Do not publish or create a remote without authorization.

## Codex Challenge lifecycle
Proceed through Understand, Plan, Build, Test, Review, Document, Ship, and Automate. Produce meaningful evidence for each stage. Respect stage approvals and keep the project achievable within one month as an individual effort.
