from backend.agents.inference import DemoInference
from backend.agents.retrieval import DemoRetriever
from backend.core.config import Settings
from backend.core.service import WorkflowService
from backend.database.store import Store


def create_demo_service(settings: Settings) -> WorkflowService:
    store = Store(settings.database_path, database_url=settings.database_url, schema=settings.database_schema)
    store.seed()
    store.recover_interrupted()
    return WorkflowService(store, DemoInference(), DemoRetriever())
