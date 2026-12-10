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
    counts,_=generate(tmp_path)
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
        assert isinstance(inv,Decimal) and inv==paid
    print("Stored counts:",counts,"invoice and payment totals:",inv)
    engine.dispose()
