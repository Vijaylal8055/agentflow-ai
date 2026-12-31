from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from backend.agents.inference import DemoInference, GroqInference
from backend.agents.retrieval import DemoRetriever, VectorRetriever
from backend.core.config import Settings
from backend.core.models import Document, DocumentInput, Instruction, Workflow, WorkflowError
from backend.core.service import ConflictError, NotFoundError, WorkflowService
from backend.database.store import Store


def create_app(settings: Settings | None = None, service: WorkflowService | None = None) -> FastAPI:
    settings = settings or Settings()
    if service is None:
        store = Store(settings.database_path, database_url=settings.database_url, schema=settings.database_schema)
        store.seed()
        store.recover_interrupted()
        inference = DemoInference() if settings.demo_mode else GroqInference(settings)
        retriever = DemoRetriever() if settings.demo_mode else VectorRetriever(settings.embedding_model)
        service = WorkflowService(store, inference, retriever)
    app = FastAPI(title="AgentFlow AI", version="0.1.0")
    app.state.service = service

    @app.get("/health")
    def health():
        return {"status": "ok", "demo_mode": settings.demo_mode}

    @app.post("/workflows", response_model=Workflow, status_code=201)
    def create(data: Instruction):
        try:
            return service.create(data.instruction)
        except WorkflowError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc

    @app.get("/workflows", response_model=list[Workflow])
    def history():
        return service.store.history()

    @app.get("/workflows/{workflow_id}", response_model=Workflow)
    def get(workflow_id: str):
        try:
            return service.get(workflow_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    def resolve(workflow_id: str, approve: bool):
        try:
            return service.approve(workflow_id) if approve else service.reject(workflow_id)
        except NotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ConflictError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post("/workflows/{workflow_id}/approve", response_model=Workflow)
    def approve(workflow_id: str):
        return resolve(workflow_id, True)

    @app.post("/workflows/{workflow_id}/reject", response_model=Workflow)
    def reject(workflow_id: str):
        return resolve(workflow_id, False)

    @app.get("/documents", response_model=list[Document])
    def documents():
        return service.store.documents()

    @app.post("/documents", response_model=Document, status_code=201)
    def add_document(data: DocumentInput):
        return service.store.add_document(data)

    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if (frontend_dist / "index.html").is_file():
        app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="console")

    return app
