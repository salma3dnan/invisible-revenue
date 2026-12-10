import os
from sqlalchemy import create_engine, select, func, insert
from app.phase3_schema import metadata
from app.phase3_import import import_file
from app.phase3_generate import generate
from decimal import Decimal
import pytest

def test_database_roundtrip(tmp_path):
    engine=create_engine("sqlite://")
    from sqlalchemy import event
    @event.listens_for(engine,"connect")
    def foreign_keys(dbapi, record):
        dbapi.execute("PRAGMA foreign_keys=ON")
    metadata.create_all(engine)
    with engine.begin() as conn:
        conn.execute(insert(metadata.tables["organizations"]).values(id=1,name="Synthetic"))
    counts,_=generate(tmp_path, customers=2, contracts=3)
    for name in counts:
        data=(tmp_path/(name+".csv")).read_bytes()
        assert import_file(engine,1,name,name+".csv",data,dry_run=True)["accepted"]==counts[name]
        assert import_file(engine,1,name,name+".csv",data)["accepted"]==counts[name]
        assert import_file(engine,1,name,name+".csv",data)["duplicate"]
        with engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(metadata.tables[name]))==counts[name]
    with engine.connect() as conn:
        inv=conn.scalar(select(func.sum(metadata.tables["invoices"].c.amount)))
        paid=conn.scalar(select(func.sum(metadata.tables["payments"].c.amount)))
        assert isinstance(inv,Decimal) and inv - paid == Decimal("125.00")
    print("Stored counts:",counts,"invoice and payment totals:",inv)
    engine.dispose()


def test_rejected_file_retains_row_evidence_without_customer_records():
    from sqlalchemy.exc import IntegrityError

    engine = create_engine("sqlite://")
    metadata.create_all(engine)
    organizations = metadata.tables["organizations"]
    batches = metadata.tables["data_imports"]
    errors = metadata.tables["import_validation_errors"]
    customers = metadata.tables["customers"]
    with engine.begin() as conn:
        conn.execute(insert(organizations).values(id=1, name="Synthetic"))
    data = b"reference,name\nC1,First\nC1,Duplicate\n"
    try:
        for dry_run in (True, False, False):
            with pytest.raises(IntegrityError):
                import_file(engine, 1, "customers", "customers.csv", data, dry_run=dry_run)
            with engine.connect() as conn:
                assert conn.scalar(select(func.count()).select_from(customers)) == 0
                assert conn.scalar(select(func.count()).select_from(batches)) == int(not dry_run)
                if not dry_run:
                    error = conn.execute(select(errors)).one()
                    assert error.source_row == 3
                    assert error.status == "constraint_violation"
    finally:
        engine.dispose()


def test_rejected_source_records_multiple_validation_errors():
    engine = create_engine("sqlite://")
    metadata.create_all(engine)
    with engine.begin() as conn:
        conn.execute(insert(metadata.tables["organizations"]).values(id=1, name="Synthetic"))
    data = b"reference,name\nC1,Valid\nC2,\nC3,=1+1\n"
    try:
        with pytest.raises(ValueError):
            import_file(engine, 1, "customers", "customers.csv", data)
        errors = metadata.tables["import_validation_errors"]
        with engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(metadata.tables["customers"])) == 0
            assert conn.execute(select(errors.c.source_row, errors.c.status).order_by(errors.c.source_row)).all() == [
                (3, "empty_cell"), (4, "unsafe_cell"),
            ]
    finally:
        engine.dispose()
