from backend.agents.graph import build_graph
from backend.agents.inference import Inference
from backend.agents.retrieval import Retriever
from backend.core.models import Workflow, WorkflowError
from backend.database.store import Store


class NotFoundError(Exception):
    pass


class ConflictError(Exception):
    pass


class WorkflowService:
    def __init__(self, store: Store, inference: Inference, retriever: Retriever):
        self.store = store
        self.inference = inference
        self.graph = build_graph(inference, retriever)

    def get(self, workflow_id: str) -> Workflow:
        workflow = self.store.get(workflow_id)
        if workflow is None:
            raise NotFoundError("Workflow not found.")
        return workflow

    def create(self, instruction: str) -> Workflow:
        plan = self.inference.plan(instruction)
        try:
            plan.validate_order()
        except ValueError as exc:
            raise WorkflowError("The generated plan was invalid.") from exc
        return self.store.create_workflow(instruction, plan)

    def reject(self, workflow_id: str) -> Workflow:
        self.get(workflow_id)
        if not self.store.transition(workflow_id, "awaiting_approval", "rejected"):
            raise ConflictError("Only pending workflows can be rejected.")
        return self.get(workflow_id)

    def approve(self, workflow_id: str) -> Workflow:
        workflow = self.get(workflow_id)
        if not self.store.transition(workflow_id, "awaiting_approval", "running"):
            raise ConflictError("Only pending workflows can be approved.")
        try:
            output = self.graph.invoke({
                "instruction": workflow.instruction, "plan": workflow.plan,
                "approved": True, "documents": self.store.documents(),
            })
            self.store.transition(workflow_id, "running", "completed", result=output["result"])
        except WorkflowError as exc:
            self.store.transition(workflow_id, "running", "failed", error=str(exc))
        except Exception:
            self.store.transition(workflow_id, "running", "failed",
                                  error="Workflow execution failed. Check the application setup.")
        return self.get(workflow_id)
