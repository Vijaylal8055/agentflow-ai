# Working guide documentation

## Changes

The user requested an end-to-end PDF guide and an updated README. The guide source covers Streamlit deployment, Supabase and Groq configuration, workflow verification, local CMD setup, and troubleshooting. A ReportLab script renders the local PDF from the Markdown source.

The README and Streamlit deployment notes now describe the current inference modes. The environment template leaves the Groq key empty for offline setup.

## Verification

- Local Pytest run produced 14 passed and 1 skipped. The PostgreSQL integration test requires a configured test database.
- The Vite production build passed.
- The release archive was generated and passed the Python zipfile integrity check.
- The five-page PDF was rendered with Poppler and all five pages were visually inspected. Poppler reported missing Symbol and ArialUnicode display fonts, while the guide's text rendered legibly.

The PDF is a generated local artifact. Its Markdown source and generation script are tracked in Git.
