import pytest

from backend.agents.inference import DemoInference
from backend.agents.retrieval import DemoRetriever
from backend.core.models import Document, Plan, Step


def test_demo_plan_has_supported_order():
    plan = DemoInference().plan("Summarize notes")
    plan.validate_order()
    assert [step.type for step in plan.steps] == ["retrieve", "summarize"]


def test_invalid_order_is_rejected():
    plan = Plan(steps=[Step(type="summarize", description="Brief"),
                       Step(type="retrieve", description="Find notes")])
    with pytest.raises(ValueError):
        plan.validate_order()


def test_demo_retrieval_ranks_relevant_note_first():
    docs = [Document(id="1", title="Launch", text="Release date"),
            Document(id="2", title="Risks", text="Rate limits")]
    assert DemoRetriever().search("rate limits", docs)[0].id == "2"
