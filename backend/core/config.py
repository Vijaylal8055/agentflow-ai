from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    groq_api_key: str = ""
    groq_model: str = ""
    demo_mode: bool = False
    database_path: Path = Path("runtime-data/agentflow.sqlite3")
    database_url: str = ""
    database_schema: str = "agentflow"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
