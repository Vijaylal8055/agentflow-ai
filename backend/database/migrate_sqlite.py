"""Copy an existing AgentFlow SQLite database into a configured PostgreSQL database."""

import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

from sqlalchemy import insert, select

from backend.core.config import Settings
from backend.database.store import Store, documents_table, workflows_table


def copy_sqlite(source: Path, target: Store) -> dict[str, int]:
    if not source.is_file():
        raise ValueError("The source SQLite database does not exist.")
    counts = {"inserted": 0, "unchanged": 0}
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as sqlite:
        sqlite.row_factory = sqlite3.Row
        sqlite.execute("BEGIN")
        with target.engine.begin() as db:
            for table in (documents_table, workflows_table):
                rows = sqlite.execute(f"SELECT * FROM {table.name}").fetchall()
                for row in rows:
                    data = dict(row)
                    existing = db.execute(select(table).where(
                        table.c.id == data["id"])).mappings().first()
                    if existing is not None:
                        if dict(existing) != data:
                            raise ValueError(f"Conflicting record in {table.name}; migration rolled back.")
                        counts["unchanged"] += 1
                    else:
                        db.execute(insert(table).values(**data))
                        counts["inserted"] += 1
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Existing SQLite file")
    args = parser.parse_args()
    settings = Settings()
    if not settings.database_url:
        parser.error("Set DATABASE_URL to the target PostgreSQL connection URL.")
    target = Store(settings.database_path, database_url=settings.database_url, schema=settings.database_schema)
    try:
        counts = copy_sqlite(args.source, target)
        print(f"Migration complete. Inserted {counts['inserted']}, unchanged {counts['unchanged']}.")
    finally:
        target.engine.dispose()


if __name__ == "__main__":
    main()
