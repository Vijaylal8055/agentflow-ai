# Testing report

## Executed checks
- Pytest returned 7 passed.
- Vite production build completed successfully.
- Earlier build-stage checks covered a local HTTP workflow and actual FAISS retrieval with Sentence Transformers.
- Example paths confirmed that .env, local credential files, and key files are ignored while .env.example remains trackable.

## Coverage
Tests cover plan ordering, demo retrieval ranking, workflow approval and rejection, persistence, duplicate approval, note creation, invalid requests, missing workflows, and persisted inference failures.

## Limitations
The browser connection to the local console timed out in both the in-app browser and Chrome. Interactive browser verification remains pending. The local development servers were stopped after the attempt.

The Groq model-list request succeeded with the supplied credential. The initially preferred model was unavailable to that account. No live inference request was made and no .env file was created. Credentials are excluded from this report.

## Follow-up verification
- A live Groq workflow using `openai/gpt-oss-20b` returned HTTP 201 for planning and completed after approval with two source IDs. The check used bundled sample notes and a temporary database.
- The browser loaded the local production console when the server was started with local-only access outside the sandbox. Generating, approving, rejecting, viewing the brief, and adding a note succeeded in demo mode.
- The live inference check used the API test client. The browser check used demo mode.
- No credential was saved to the repository.
