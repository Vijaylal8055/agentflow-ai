from datetime import datetime, timezone
from pathlib import Path
import re
from uuid import uuid4

from sqlalchemy import Column, MetaData, Table, Text, create_engine, insert, select, update
from sqlalchemy.engine import URL, make_url
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateSchema

from backend.core.models import Brief, Document, DocumentInput, Plan, Workflow

metadata = MetaData()
documents_table = Table(
    "documents", metadata,
    Column("id", Text, primary_key=True),
    Column("title", Text, nullable=False),
    Column("text", Text, nullable=False),
)
workflows_table = Table(
    "workflows", metadata,
    Column("id", Text, primary_key=True),
    Column("instruction", Text, nullable=False),
    Column("plan", Text, nullable=False),
    Column("state", Text, nullable=False),
    Column("created_at", Text, nullable=False),
    Column("updated_at", Text, nullable=False),
    Column("result", Text),
    Column("error", Text),
)

SAMPLE_DOCUMENTS = [
    {"id": "sample-launch", "title": "Launch notes", "text": "The project launch is planned for the end of the month. The team will prepare a short demo and setup guide."},
    {"id": "sample-progress", "title": "Progress notes", "text": "The team completed the interface sketches. The workflow approval flow is the next milestone."},
    {"id": "sample-risks", "title": "Project risks", "text": "Inference rate limits may delay results. The team will test failure handling and provide a local demonstration mode."},
]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: Path | None = None, *, database_url: str = "",
                 schema: str = "agentflow"):
        if database_url:
            if not re.fullmatch(r"agentflow(?:_[a-z0-9_]+)?", schema) or len(schema) > 63:
                raise ValueError("Database schema must be an AgentFlow schema name.")
            url = make_url(database_url)
            if url.get_backend_name() not in {"postgres", "postgresql"}:
                raise ValueError("DATABASE_URL must be a PostgreSQL connection URL.")
            url = url.set(drivername="postgresql+psycopg")
            engine = create_engine(
                url, poolclass=NullPool, connect_args={"prepare_threshold": None})
            with engine.begin() as db:
                db.execute(CreateSchema(schema, if_not_exists=True))
            self.engine = engine.execution_options(schema_translate_map={None: schema})
        else:
            if path is None:
                raise ValueError("A SQLite path or PostgreSQL URL is required.")
            path.parent.mkdir(parents=True, exist_ok=True)
            url = URL.create("sqlite", database=str(path))
            self.engine = create_engine(url, poolclass=NullPool, connect_args={"timeout": 10})
        metadata.create_all(self.engine)

    def add_document(self, data: DocumentInput) -> Document:
        doc = Document(id=str(uuid4()), **data.model_dump())
        with self.engine.begin() as db:
            db.execute(insert(documents_table).values(**doc.model_dump()))
        return doc

    def documents(self) -> list[Document]:
        with self.engine.connect() as db:
            rows = db.execute(select(documents_table).order_by(documents_table.c.id)).mappings().all()
        return [Document(**row) for row in rows]

    def seed(self) -> None:
        with self.engine.begin() as db:
            for doc in SAMPLE_DOCUMENTS:
                exists = db.execute(select(documents_table.c.id).where(
                    documents_table.c.id == doc["id"])).first()
                if not exists:
                    db.execute(insert(documents_table).values(**doc))

    def create_workflow(self, instruction: str, plan: Plan) -> Workflow:
        stamp = now()
        workflow = Workflow(id=str(uuid4()), instruction=instruction, plan=plan,
                            state="awaiting_approval", created_at=stamp, updated_at=stamp)
        with self.engine.begin() as db:
            db.execute(insert(workflows_table).values(
                id=workflow.id, instruction=instruction, plan=plan.model_dump_json(),
                state=workflow.state, created_at=stamp, updated_at=stamp))
        return workflow

    @staticmethod
    def decode(row) -> Workflow:
        data = dict(row)
        data["plan"] = Plan.model_validate_json(data["plan"])
        if data["result"]:
            data["result"] = Brief.model_validate_json(data["result"])
        return Workflow(**data)

    def get(self, workflow_id: str) -> Workflow | None:
        with self.engine.connect() as db:
            row = db.execute(select(workflows_table).where(
                workflows_table.c.id == workflow_id)).mappings().first()
        return self.decode(row) if row else None

    def history(self) -> list[Workflow]:
        with self.engine.connect() as db:
            rows = db.execute(select(workflows_table).order_by(
                workflows_table.c.created_at.desc())).mappings().all()
        return [self.decode(row) for row in rows]

    def recover_interrupted(self) -> None:
        """Mark interrupted runs after restarting the single-process app."""
        with self.engine.begin() as db:
            db.execute(update(workflows_table).where(workflows_table.c.state == "running").values(
                state="failed", updated_at=now(),
                error="Workflow was interrupted by an application restart. Create a new plan to retry."))

    def transition(self, workflow_id: str, old: str, new: str,
                   result: Brief | None = None, error: str | None = None) -> bool:
        with self.engine.begin() as db:
            cursor = db.execute(update(workflows_table).where(
                workflows_table.c.id == workflow_id, workflows_table.c.state == old).values(
                    state=new, updated_at=now(),
                    result=result.model_dump_json() if result else None, error=error))
            return cursor.rowcount == 1
