import os

import pytest
from sqlalchemy import update

from backend.agents.inference import DemoInference
from backend.core.models import DocumentInput
from backend.database.migrate_sqlite import copy_sqlite
from backend.database.store import Store, documents_table


def test_copy_preserves_records_and_can_be_repeated(tmp_path):
    source_path = tmp_path / "source.sqlite3"
    source = Store(source_path)
    source.seed()
    flow = source.create_workflow("Summarize launch", DemoInference().plan("Summarize launch"))
    target = Store(tmp_path / "target.sqlite3")
    assert copy_sqlite(source_path, target) == {"inserted": 4, "unchanged": 0}
    assert target.get(flow.id) == flow
    assert target.documents() == source.documents()
    assert copy_sqlite(source_path, target) == {"inserted": 0, "unchanged": 4}


def test_copy_rejects_conflicting_records(tmp_path):
    source_path = tmp_path / "source.sqlite3"
    source = Store(source_path)
    source.seed()
    target = Store(tmp_path / "target.sqlite3")
    copy_sqlite(source_path, target)
    with target.engine.begin() as db:
        db.execute(update(documents_table).where(
            documents_table.c.id == "sample-launch").values(title="Changed"))
    source.add_document(DocumentInput(title="New", text="A new note"))
    with pytest.raises(ValueError, match="Conflicting record"):
        copy_sqlite(source_path, target)
    assert len(target.documents()) == 3


@pytest.mark.skipif(not os.environ.get("TEST_DATABASE_URL"), reason="No disposable PostgreSQL database")
def test_postgres_persistence_and_transitions(tmp_path):
    store = Store(path=None, database_url=os.environ["TEST_DATABASE_URL"])
    try:
        note = store.add_document(DocumentInput(title="PostgreSQL test", text="Integration note"))
        flow = store.create_workflow("Summarize test", DemoInference().plan("Summarize test"))
        assert store.transition(flow.id, "awaiting_approval", "running")
        assert not store.transition(flow.id, "awaiting_approval", "running")
        assert store.transition(flow.id, "running", "rejected")
        assert store.get(flow.id).state == "rejected"
        assert note in store.documents()
        source_path = tmp_path / "source.sqlite3"
        source = Store(source_path)
        source.add_document(DocumentInput(title="Migrated test", text="Copied from SQLite"))
        assert copy_sqlite(source_path, store) == {"inserted": 1, "unchanged": 0}
        assert copy_sqlite(source_path, store) == {"inserted": 0, "unchanged": 1}
    finally:
        store.engine.dispose()
