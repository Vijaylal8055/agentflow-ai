from backend.agents.inference import DemoInference, GroqInference
from backend.core.config import Settings
from backend.core.demo_service import create_streamlit_service


def test_streamlit_uses_groq_for_plan_and_approved_brief(monkeypatch, tmp_path):
    calls = []

    def fake_request(self, system, payload):
        calls.append(payload)
        if "documents" not in payload:
            return {"steps": [
                {"type": "retrieve", "description": "Find notes"},
                {"type": "summarize", "description": "Write brief"},
            ]}
        return {
            "summary": "Launch brief",
            "key_points": ["Launch planned"],
            "source_ids": [payload["documents"][0]["id"]],
        }

    monkeypatch.setattr(GroqInference, "request", fake_request)
    settings = Settings(_env_file=None, database_url="", database_path=tmp_path / "test.db",
                        groq_api_key="test-key", groq_model="test-model")
    service = create_streamlit_service(settings)
    assert isinstance(service.inference, GroqInference)
    flow = service.create("Summarize launch notes")
    assert len(calls) == 1
    result = service.approve(flow.id)
    assert result.state == "completed"
    assert result.result.summary == "Launch brief"
    assert result.result.provider == "groq"
    assert result.result.model == "test-model"
    assert service.get(flow.id).result.model == "test-model"
    assert len(calls) == 2
    assert calls[1]["documents"]


def test_streamlit_without_groq_uses_demo(tmp_path):
    settings = Settings(_env_file=None, database_url="", database_path=tmp_path / "test.db",
                        groq_api_key="", groq_model="test-model")
    assert isinstance(create_streamlit_service(settings).inference, DemoInference)
