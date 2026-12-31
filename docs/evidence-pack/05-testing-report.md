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
