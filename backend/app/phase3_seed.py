"""Create, seed and reset explicitly marked synthetic PostgreSQL tenants."""

import argparse
import json
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from sqlalchemy import delete, insert, select, text

from app.db import get_engine
from app.workspace.schema import metadata
from app.phase3_generate import generate
from app.phase3_import import import_file
from app.phase3_schema import demo_tenants

DEMO_LOCK_NAMESPACE = 721352


def create_demo(engine, *, seed, customers, contracts):
    if not 1 <= customers <= contracts:
        raise ValueError("Choose at least one customer and one contract per customer")
    organizations = metadata.tables["organizations"]
    with engine.begin() as conn:
        organization_id = conn.scalar(insert(organizations).values(
            name="Invisible Revenue synthetic demo",
        ).returning(organizations.c.id))
        conn.execute(insert(demo_tenants).values(
            organization_id=organization_id, seed=seed, customers=customers, contracts=contracts,
        ))
    return organization_id


@contextmanager
def _locked_demo(engine, organization_id):
    if engine.dialect.name != "postgresql":
        raise ValueError("The managed demo workflow requires PostgreSQL")
    lock_args = {"namespace": DEMO_LOCK_NAMESPACE, "organization_id": organization_id}
    with engine.connect() as conn:
        conn.execute(text("SELECT pg_advisory_lock(:namespace, :organization_id)"), lock_args)
        try:
            demo = conn.execute(select(demo_tenants).where(
                demo_tenants.c.organization_id == organization_id
            )).mappings().one_or_none()
            if demo is None:
                raise ValueError("Organization is not a managed synthetic demo")
            yield demo
        finally:
            conn.execute(text("SELECT pg_advisory_unlock(:namespace, :organization_id)"), lock_args)


def seed_demo(engine, organization_id):
    """A failed run can resume by submitting the same fixture files again."""
    with _locked_demo(engine, organization_id) as demo, TemporaryDirectory(prefix="ir-fixture-") as directory:
        root = Path(directory)
        counts, _ = generate(root, demo["seed"], customers=demo["customers"], contracts=demo["contracts"])
        outcomes = {}
        for name in counts:
            filename = f"{name}.csv"
            outcomes[name] = import_file(engine, organization_id, name, filename, (root / filename).read_bytes())
        return outcomes


def reset_demo(engine, organization_id):
    """Clear only the records owned by an explicitly marked synthetic demo."""
    with _locked_demo(engine, organization_id), engine.begin() as conn:
        # Serialize with all imports, including writers outside the seed CLI.
        org = metadata.tables["organizations"]
        conn.scalar(select(org.c.id).where(org.c.id == organization_id).with_for_update())
        for table in reversed(metadata.sorted_tables):
            if table.name not in {demo_tenants.name, "web_memberships"} and "organization_id" in table.c:
                conn.execute(delete(table).where(table.c.organization_id == organization_id))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    create = commands.add_parser("create")
    create.add_argument("--seed", type=int, default=2026)
    create.add_argument("--customers", type=int, default=400)
    create.add_argument("--contracts", type=int, default=750)
    for command in ("seed", "reset"):
        subparser = commands.add_parser(command)
        subparser.add_argument("organization_id", type=int)
    args = parser.parse_args()
    engine = get_engine()
    if engine.dialect.name != "postgresql":
        parser.error("The managed demo workflow requires PostgreSQL")
    if args.command == "create":
        print(create_demo(engine, seed=args.seed, customers=args.customers, contracts=args.contracts))
    elif args.command == "seed":
        print(json.dumps(seed_demo(engine, args.organization_id), sort_keys=True))
    else:
        reset_demo(engine, args.organization_id)
        print(f"Reset managed demo organization {args.organization_id}")


if __name__ == "__main__":
    main()
