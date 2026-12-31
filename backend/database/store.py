import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from backend.core.models import Brief, Document, DocumentInput, Plan, Workflow


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY, title TEXT NOT NULL, text TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS workflows (
                    id TEXT PRIMARY KEY, instruction TEXT NOT NULL, plan TEXT NOT NULL,
                    state TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                    result TEXT, error TEXT
                );
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def add_document(self, data: DocumentInput) -> Document:
        doc = Document(id=str(uuid4()), **data.model_dump())
        with self.connection() as db:
            db.execute("INSERT INTO documents VALUES (?, ?, ?)", (doc.id, doc.title, doc.text))
        return doc

    def documents(self) -> list[Document]:
        with self.connection() as db:
            rows = db.execute("SELECT * FROM documents ORDER BY rowid").fetchall()
        return [Document(**dict(row)) for row in rows]

    def seed(self) -> None:
        with self.connection() as db:
            db.executemany("INSERT OR IGNORE INTO documents VALUES (?, ?, ?)", [
                ("sample-launch", "Launch notes", "The project launch is planned for the end of the month. The team will prepare a short demo and setup guide."),
                ("sample-progress", "Progress notes", "The team completed the interface sketches. The workflow approval flow is the next milestone."),
                ("sample-risks", "Project risks", "Inference rate limits may delay results. The team will test failure handling and provide a local demonstration mode."),
            ])

    def create_workflow(self, instruction: str, plan: Plan) -> Workflow:
        stamp = now()
        workflow = Workflow(id=str(uuid4()), instruction=instruction, plan=plan,
                            state="awaiting_approval", created_at=stamp, updated_at=stamp)
        with self.connection() as db:
            db.execute("INSERT INTO workflows VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                       (workflow.id, instruction, plan.model_dump_json(), workflow.state,
                        stamp, stamp, None, None))
        return workflow

    @staticmethod
    def decode(row) -> Workflow:
        data = dict(row)
        data["plan"] = Plan.model_validate_json(data["plan"])
        if data["result"]:
            data["result"] = Brief.model_validate_json(data["result"])
        return Workflow(**data)

    def get(self, workflow_id: str) -> Workflow | None:
        with self.connection() as db:
            row = db.execute("SELECT * FROM workflows WHERE id = ?", (workflow_id,)).fetchone()
        return self.decode(row) if row else None

    def history(self) -> list[Workflow]:
        with self.connection() as db:
            rows = db.execute("SELECT * FROM workflows ORDER BY created_at DESC").fetchall()
        return [self.decode(row) for row in rows]

    def recover_interrupted(self) -> None:
        """Mark interrupted runs after restarting the single-process local app."""
        with self.connection() as db:
            db.execute(
                "UPDATE workflows SET state = 'failed', updated_at = ?, error = ? WHERE state = 'running'",
                (now(), "Workflow was interrupted by an application restart. Create a new plan to retry."))

    def transition(self, workflow_id: str, old: str, new: str,
                   result: Brief | None = None, error: str | None = None) -> bool:
        with self.connection() as db:
            cursor = db.execute(
                "UPDATE workflows SET state = ?, updated_at = ?, result = ?, error = ? WHERE id = ? AND state = ?",
                (new, now(), result.model_dump_json() if result else None, error, workflow_id, old))
            return cursor.rowcount == 1
