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
    url = f"sqlite:///{tmp_path / 'migration.sqlite3'}"
    run_alembic(url, "upgrade", "head")
    engine = create_engine(url)
    assert {"organizations", "customers", "contracts"}.issubset(set(inspect(engine).get_table_names()))
    with engine.connect() as connection:
        assert connection.execute(text("SELECT version_num FROM alembic_version")).scalar_one() == "b02151f4a9df"
    run_alembic(url, "downgrade", "base")
    assert not ({"organizations", "customers", "contracts"} & set(inspect(engine).get_table_names()))
    engine.dispose()
