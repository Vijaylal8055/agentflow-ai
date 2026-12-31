from fastapi.testclient import TestClient

from backend.agents.inference import DemoInference
from backend.api.app import create_app
from backend.core.config import Settings
from backend.database.store import Store


def test_interrupted_run_is_reported_after_restart(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    store = Store(settings.database_path)
    flow = store.create_workflow("Summarize notes", DemoInference().plan("Summarize notes"))
    assert store.transition(flow.id, "awaiting_approval", "running")
    with TestClient(create_app(settings)) as client:
        restored = client.get(f"/workflows/{flow.id}").json()
        assert restored["state"] == "failed"
        assert "interrupted" in restored["error"]


def test_blank_inputs_are_rejected(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as client:
        assert client.post("/workflows", json={"instruction": "   "}).status_code == 422
        assert client.post("/documents", json={"title": "Notes", "text": "   "}).status_code == 422
