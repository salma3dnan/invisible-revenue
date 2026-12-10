"""Import financial source files using a trusted offline database connection."""

import hashlib
import json
from datetime import date
from pathlib import PurePath

from sqlalchemy import insert, select
from sqlalchemy.exc import DataError, IntegrityError

from app.models import Contract, Customer
from app.phase3_ingest import parse_source
from app.phase3_schema import metadata


SUPPORTED_SOURCES = {
    "customers", "contracts", "billing_schedules", "service_deliveries",
    "invoices", "invoice_lines", "payments", "payment_allocations",
    "contract_amendments", "discount_approvals", "credit_notes",
}


def _write_row(conn, organization_id, table_name, filename, digest, row):
    row = dict(row)
    reference = row.pop("reference", None)
    if not isinstance(reference, str) or not reference.strip() or len(reference) > 80:
        raise ValueError("Invalid reference")
    source_row = row.pop("source_row")
    row.pop("source_digest")

    if table_name == "customers":
        if set(row) != {"name"} or not isinstance(row["name"], str) or len(row["name"]) > 200:
            raise ValueError("Invalid customer")
        customer_id = conn.scalar(insert(Customer.__table__).values(
            organization_id=organization_id, reference=reference, **row
        ).returning(Customer.id))
        conn.execute(insert(metadata.tables["customer_registry"]).values(
            organization_id=organization_id, reference=reference, source_id=customer_id
        ))
    elif table_name == "contracts":
        customer_ref = row.pop("customer_ref", None)
        if not isinstance(customer_ref, str) or set(row) != {"amount", "currency"}:
            raise ValueError("Invalid contract fields")
        registry = metadata.tables["customer_registry"]
        customer_id = conn.scalar(
            select(registry.c.source_id)
            .join(Customer.__table__, Customer.id == registry.c.source_id)
            .where(registry.c.organization_id == organization_id,
                   registry.c.reference == customer_ref,
                   Customer.organization_id == organization_id)
        )
        if customer_id is None:
            raise ValueError("Unknown customer reference")
        contract_id = conn.scalar(insert(Contract.__table__).values(
            customer_id=customer_id, organization_id=organization_id, reference=reference, **row
        ).returning(Contract.id))
        conn.execute(insert(metadata.tables["contract_registry"]).values(
            organization_id=organization_id, reference=reference, source_id=contract_id
        ))
    else:
        table = metadata.tables[table_name]
        lineage = {
            "organization_id": organization_id,
            "reference": reference,
            "source_file": filename,
            "source_row": source_row,
            "source_digest": digest,
        }
        if row.keys() != set(table.c.keys()) - lineage.keys():
            raise ValueError("Missing or unexpected fields")
        conn.execute(insert(table).values(**lineage, **row))


def import_file(engine, organization_id, table_name, filename, data, *, dry_run=False, column_mapping=None):
    if table_name not in SUPPORTED_SOURCES:
        raise ValueError("Unsupported source")

    filename = PurePath(filename.replace("\\", "/")).name
    extension = PurePath(filename).suffix.lower()
    filename = filename[:255]
    digest = hashlib.sha256(data).hexdigest()
    key = hashlib.sha256(f"{table_name}:{digest}".encode()).hexdigest()
    if column_mapping:
        mapping_key = json.dumps(column_mapping, sort_keys=True)
        key = hashlib.sha256(f"{key}:{mapping_key}".encode()).hexdigest()
    batch = metadata.tables["data_imports"]
    org = metadata.tables["organizations"]
    failure = None
    with engine.begin() as conn:
        if conn.dialect.name == "sqlite":
            # Legacy SQLite drivers do not begin a transaction on SELECT.
            conn.exec_driver_sql("BEGIN IMMEDIATE")
        # Hold the organization lock through the outcome write.
        if conn.scalar(select(org.c.id).where(org.c.id == organization_id).with_for_update()) is None:
            raise ValueError("Unknown organization")
        if conn.scalar(select(batch.c.reference).where(
            batch.c.organization_id == organization_id, batch.c.reference == key
        )) is not None:
            return {"accepted": 0, "duplicate": True}

        source_row = 1
        savepoint = conn.begin_nested()
        try:
            rows = parse_source(data, extension, column_mapping=column_mapping)
            if not rows:
                raise ValueError("File contains no records")
            for row in rows:
                source_row = row["source_row"]
                _write_row(conn, organization_id, table_name, filename, digest, row)
        except (ValueError, DataError, IntegrityError) as error:
            savepoint.rollback()
            failure = error
        else:
            if dry_run:
                savepoint.rollback()
            else:
                savepoint.commit()

        evidence = {
            "organization_id": organization_id,
            "recorded_on": date.today(),
            "source_file": filename,
            "source_digest": digest,
            "source_row": 1,
        }
        if not dry_run and failure is None:
            conn.execute(insert(batch).values(**evidence, reference=key, status="accepted"))
        elif not dry_run:
            # Repeated failures preserve the original evidence. Corrected
            # dependencies can still make this same file importable later.
            rejected_key = f"rejected:{key}"
            already_rejected = conn.scalar(select(batch.c.reference).where(
                batch.c.organization_id == organization_id, batch.c.reference == rejected_key
            ))
            if already_rejected is None:
                conn.execute(insert(batch).values(**evidence, reference=rejected_key, status="rejected"))
                errors = metadata.tables["import_validation_errors"]
                evidence["source_row"] = getattr(failure, "source_row", source_row)
                code = "constraint_violation" if isinstance(failure, IntegrityError) else "invalid_source"
                conn.execute(insert(errors).values(
                    **evidence, reference=rejected_key, batch_ref=rejected_key, status=code
                ))

    if failure is not None:
        raise failure
    return {"accepted": len(rows), "duplicate": False, "dry_run": dry_run}
