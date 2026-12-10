"""Real PostgreSQL integration on the disposable CI database only."""
import os
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from sqlalchemy import create_engine, insert, select, func, delete
from sqlalchemy.exc import IntegrityError
import pytest
from app.phase3_schema import metadata
from app.phase3_import import import_file

@pytest.fixture
def database():
    url=os.environ.get("PHASE3_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Dedicated PostgreSQL integration database not configured")
    engine=create_engine(url)
    assert engine.dialect.name=="postgresql"
    with engine.begin() as conn:
        org=metadata.tables["organizations"]
        ids=[conn.execute(insert(org).values(name="Phase 3 integration tenant").returning(org.c.id)).scalar_one() for _ in range(2)]
    yield engine, ids
    with engine.begin() as conn:
        for table in reversed(metadata.sorted_tables):
            if "organization_id" in table.c:
                conn.execute(delete(table).where(table.c.organization_id.in_(ids)))
            elif table.name=="contracts":
                # Contracts are removed before customers via the explicit cleanup below.
                pass
        conn.execute(delete(org).where(org.c.id.in_(ids)))
    engine.dispose()

def test_concurrent_duplicate_and_rollback(database):
    engine,(a,b)=database
    customers=metadata.tables["customers"]
    data=b"reference,name\nPG-C1,Synthetic customer\n"
    def run(_):
        return import_file(engine,a,"customers","customers.csv",data)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(run,range(2)))
    assert sorted(r["accepted"] for r in results)==[0,1]
    assert sum(r["duplicate"] for r in results)==1
    assert import_file(engine,b,"customers","customers.csv",data)["accepted"]==1
    with pytest.raises(IntegrityError):
        import_file(engine,a,"customers","invalid.csv",b"reference,name\nPG-C2,Valid\nPG-C1,Duplicate\n")
    assert import_file(engine,a,"customers","preview.csv",b"reference,name\nPG-C3,Preview\n",dry_run=True)["accepted"]==1
    with engine.connect() as conn:
        assert conn.scalar(select(func.count()).select_from(customers).where(customers.c.organization_id==a))==1
        assert conn.scalar(select(func.count()).select_from(customers).where(customers.c.organization_id==b))==1
    print("PostgreSQL concurrent duplicate, tenant-scoped batch, rollback and dry-run checks passed")
