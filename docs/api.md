# API reference

Start FastAPI as described in the [README](../README.md). Interactive OpenAPI documentation is available at http://127.0.0.1:8000/docs.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | /health | Report availability and demo mode |
| POST | /workflows | Generate and store a proposed plan |
| GET | /workflows | List workflow history |
| GET | /workflows/{id} | Retrieve a workflow |
| POST | /workflows/{id}/approve | Run a pending plan |
| POST | /workflows/{id}/reject | Reject a pending plan |
| GET | /documents | List project notes |
| POST | /documents | Add a project note |

## Example requests
Create a workflow with JSON

```json
{"instruction":"Summarize the project launch notes"}
```

The response includes an ID, plan, state, and creation and update times. Use the ID with the approval or rejection endpoint. Completed workflows include a result with summary, key_points, and source_ids.

Add a note with JSON

```json
{"title":"Schedule","text":"The next review is Friday."}
```

Invalid input returns 422. Unknown workflow IDs return 404. Resolving a workflow that is no longer awaiting approval returns 409. Plan generation failures can return 503. Execution failures are recorded in the workflow with state failed and an error message.
