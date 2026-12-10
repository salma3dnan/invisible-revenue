"""Exercise the real Alembic upgrade and downgrade commands on disposable SQLite."""

import os
from pathlib import Path
import subprocess
import sys

from sqlalchemy import create_engine, inspect, text

BACKEND = Path(__file__).resolve().parents[1]


def run_alembic(database_url: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "alembic", "-c", "alembic.ini", *args],
        cwd=BACKEND,
        env={**os.environ, "DATABASE_URL": database_url},
        capture_output=True,
        text=True,
        check=True,
    )


def test_initial_migration_roundtrip(tmp_path):
    from alembic.config import Config
    from alembic.script import ScriptDirectory
    head = ScriptDirectory.from_config(Config(str(BACKEND / "alembic.ini"))).get_current_head()
    url = f"sqlite:///{tmp_path / 'migration.sqlite3'}"
    engine = create_engine(url)
    def check(revision, present, absent=()):
        assert set(present).issubset(inspect(engine).get_table_names())
        assert not set(absent).intersection(inspect(engine).get_table_names())
        with engine.connect() as connection:
            assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == revision
    foundation = {"organizations", "customers", "contracts"}
    financial = {"invoices", "payments", "payment_allocations", "billing_schedules"}
    run_alembic(url, "upgrade", "b02151f4a9df")
    check("b02151f4a9df", foundation, financial)
    assert set(inspect(engine).get_table_names()) == foundation | {"alembic_version"}
    with engine.begin() as connection:
        connection.execute(text("INSERT INTO organizations (id, name) VALUES (1, 'Old organization')"))
        connection.execute(text(
            "INSERT INTO customers (id, organization_id, reference, name) VALUES (1, 1, 'C1', 'Old customer')"
        ))
        connection.execute(text(
            "INSERT INTO contracts (id, customer_id, reference, amount, currency) VALUES (1, 1, 'K1', 75, 'MYR')"
        ))
    run_alembic(url, "upgrade", "c31a0f1d0001")
    check("c31a0f1d0001", foundation | financial)
    run_alembic(url, "upgrade", "head")
    check(head, foundation | financial)
    with engine.connect() as connection:
        assert connection.scalar(text("SELECT organization_id FROM contracts WHERE id = 1")) == 1
    from app.detection.schema import metadata
    from app import identity_schema  # Include interactive identity tables in the schema check.
    assert set(inspect(engine).get_table_names()) == set(metadata.tables) | {"alembic_version"}
    run_alembic(url, "downgrade", "b02151f4a9df")
    check("b02151f4a9df", foundation, financial)
    run_alembic(url, "upgrade", "head")
    check(head, foundation | financial)
    run_alembic(url, "downgrade", "base")
    assert not (foundation | financial).intersection(inspect(engine).get_table_names())
    engine.dispose()
