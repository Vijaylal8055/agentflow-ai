from fastapi.testclient import TestClient

from backend.api.app import create_app
from backend.core.config import Settings


def test_approval_and_persistence(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as client:
        response = client.post("/workflows", json={"instruction": "Summarize launch notes"})
        assert response.status_code == 201
        flow = response.json()
        assert flow["state"] == "awaiting_approval"
        assert flow["result"] is None
        response = client.post(f"/workflows/{flow['id']}/approve")
        assert response.status_code == 200
        assert response.json()["state"] == "completed"
        assert response.json()["result"]["source_ids"]
        assert client.post(f"/workflows/{flow['id']}/approve").status_code == 409
    with TestClient(create_app(settings)) as client:
        assert client.get(f"/workflows/{flow['id']}").json()["state"] == "completed"


def test_reject_and_add_note(tmp_path):
    settings = Settings(demo_mode=True, database_path=tmp_path / "test.sqlite3")
    with TestClient(create_app(settings)) as client:
        note = client.post("/documents", json={"title": "Schedule", "text": "Review on Friday"})
        assert note.status_code == 201
        assert note.json() in client.get("/documents").json()
        flow = client.post("/workflows", json={"instruction": "Summarize schedule"}).json()
        assert client.post(f"/workflows/{flow['id']}/reject").json()["state"] == "rejected"
        assert client.post(f"/workflows/{flow['id']}/approve").status_code == 409
        assert client.get("/workflows/missing").status_code == 404
