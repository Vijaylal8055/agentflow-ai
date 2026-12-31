from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from backend.agents.inference import Inference
from backend.agents.retrieval import Retriever
from backend.core.models import Brief, Document, Plan, WorkflowError


class GraphState(TypedDict, total=False):
    instruction: str
    plan: Plan
    approved: bool
    documents: list[Document]
    selected: list[Document]
    result: Brief


def build_graph(inference: Inference, retriever: Retriever):
    def coordinate(state: GraphState) -> dict:
        if not state.get("approved"):
            raise WorkflowError("Workflow approval is required.")
        try:
            state["plan"].validate_order()
        except ValueError as exc:
            raise WorkflowError("The stored plan is invalid.") from exc
        return {}

    def retrieve(state: GraphState) -> dict:
        selected = retriever.search(state["instruction"], state["documents"])
        if not selected:
            raise WorkflowError("Add at least one project note before running a workflow.")
        return {"selected": selected}

    def summarize(state: GraphState) -> dict:
        result = inference.summarize(state["instruction"], state["selected"])
        valid_ids = {doc.id for doc in state["selected"]}
        if not set(result.source_ids).issubset(valid_ids):
            raise WorkflowError("The generated brief referenced unknown notes.")
        return {"result": result}

    graph = StateGraph(GraphState)
    graph.add_node("coordinate", coordinate)
    graph.add_node("retrieve", retrieve)
    graph.add_node("summarize", summarize)
    graph.add_edge(START, "coordinate")
    graph.add_edge("coordinate", "retrieve")
    graph.add_edge("retrieve", "summarize")
    graph.add_edge("summarize", END)
    return graph.compile()
