from backend.agents.inference import DemoInference, GroqInference
from backend.agents.retrieval import DemoRetriever
from backend.core.config import Settings
from backend.core.service import WorkflowService
from backend.database.store import Store


def create_streamlit_service(settings: Settings) -> WorkflowService:
    store = Store(settings.database_path, database_url=settings.database_url, schema=settings.database_schema)
    store.seed()
    store.recover_interrupted()
    inference = GroqInference(settings) if settings.groq_api_key and settings.groq_model else DemoInference()
    return WorkflowService(store, inference, DemoRetriever())
