"""Trusted offline import service. No HTTP routes; caller must control database access."""
from pathlib import PurePath
from sqlalchemy import select, insert
from app.phase3_schema import metadata, SPECS
from app.phase3_ingest import parse_source
from app.models import Customer, Contract
import hashlib
from datetime import date

def import_file(engine, organization_id, table_name, filename, data, *, dry_run=False):
    if table_name not in {"customers","contracts","billing_schedules","service_deliveries","invoices","invoice_lines","payments","payment_allocations"}:
        raise ValueError("Unsupported source")
    filename=PurePath(filename).name
    rows=parse_source(data,PurePath(filename).suffix.lower())
    digest=hashlib.sha256(data).hexdigest()
    batch=metadata.tables["data_imports"]
    key=hashlib.sha256((table_name+":"+digest).encode()).hexdigest()
    with engine.connect() as conn:
        tx=conn.begin()
        try:
            # Serialize imports for the organization on PostgreSQL.
            org=metadata.tables["organizations"]
            if conn.execute(select(org.c.id).where(org.c.id==organization_id).with_for_update()).scalar_one_or_none() is None:
                raise ValueError("Unknown organization")
            if conn.execute(select(batch.c.reference).where(batch.c.organization_id==organization_id,batch.c.reference==key)).first():
                tx.rollback()
                return {"accepted":0,"duplicate":True}
            for row in rows:
                row=dict(row)
                ref=row.pop("reference")
                if not isinstance(ref,str) or not ref or len(ref)>80:
                    raise ValueError("Invalid reference")
                source_row=row.pop("source_row")
                row.pop("source_digest")
                if table_name=="customers":
                    if set(row)!={"name"} or not row["name"]:
                        raise ValueError("Invalid customer")
                    ident=conn.execute(insert(Customer.__table__).values(organization_id=organization_id,reference=ref,**row).returning(Customer.id)).scalar_one()
                    conn.execute(insert(metadata.tables["customer_registry"]).values(organization_id=organization_id,reference=ref,source_id=ident))
                elif table_name=="contracts":
                    customer_ref=row.pop("customer_ref")
                    registry=metadata.tables["customer_registry"]
                    ident=conn.execute(select(registry.c.source_id).join(Customer.__table__,Customer.id==registry.c.source_id).where(registry.c.organization_id==organization_id,registry.c.reference==customer_ref,Customer.organization_id==organization_id)).scalar_one()
                    cid=conn.execute(insert(Contract.__table__).values(customer_id=ident,reference=ref,**row).returning(Contract.id)).scalar_one()
                    conn.execute(insert(metadata.tables["contract_registry"]).values(organization_id=organization_id,reference=ref,source_id=cid))
                else:
                    table=metadata.tables[table_name]
                    allowed=set(table.c.keys())-{"organization_id","reference","source_file","source_row","source_digest"}
                    if set(row)!=allowed:
                        raise ValueError("Missing or unexpected fields")
                    conn.execute(insert(table).values(organization_id=organization_id,reference=ref,source_file=filename,source_row=source_row,source_digest=digest,**row))
            conn.execute(insert(batch).values(organization_id=organization_id,reference=key,recorded_on=date.today(),status="accepted",source_file=filename,source_row=1,source_digest=digest))
            if dry_run:
                tx.rollback()
            else:
                tx.commit()
            return {"accepted":len(rows),"duplicate":False,"dry_run":dry_run}
        except Exception:
            tx.rollback()
            raise
