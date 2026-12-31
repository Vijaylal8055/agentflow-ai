from fastapi.testclient import TestClient

from backend.agents.inference import DemoInference
from backend.agents.retrieval import DemoRetriever
from backend.api.app import create_app
from backend.core.config import Settings
from backend.core.models import WorkflowError
from backend.core.service import WorkflowService
from backend.database.store import Store


class FailingInference(DemoInference):
    def summarize(self, instruction, documents):
        raise WorkflowError("Inference is temporarily unavailable.")


def test_execution_failure_is_persisted(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    store = Store(settings.database_path)
    store.seed()
    service = WorkflowService(store, FailingInference(), DemoRetriever())
    with TestClient(create_app(settings, service)) as client:
        flow = client.post("/workflows", json={"instruction": "Summarize launch"}).json()
        result = client.post(f"/workflows/{flow['id']}/approve").json()
        assert result["state"] == "failed"
        assert result["error"] == "Inference is temporarily unavailable."
        assert result["result"] is None
        assert client.get(f"/workflows/{flow['id']}").json() == result
        assert client.post(f"/workflows/{flow['id']}/approve").status_code == 409


def test_invalid_requests_and_missing_workflows(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as client:
        assert client.post("/workflows", json={"instruction": ""}).status_code == 422
        assert client.post("/documents", json={"title": "Missing text"}).status_code == 422
        assert client.post("/workflows/missing/approve").status_code == 404
        assert client.post("/workflows/missing/reject").status_code == 404
