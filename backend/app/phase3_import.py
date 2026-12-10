"""Import financial source files using a trusted offline database connection."""

import hashlib
import json
from datetime import date
from pathlib import PurePath

from sqlalchemy import insert, select
from sqlalchemy.exc import DataError, IntegrityError

from app.models import Contract, Customer
from app.phase3_access import require_import_access
from app.phase3_ingest import SourceValidationError, parse_source
from app.phase3_schema import DETAIL_SOURCES, import_batch_events, metadata


SUPPORTED_SOURCES = {
    "customers", "contracts", "billing_schedules", "service_deliveries",
    "invoices", "invoice_lines", "payments", "payment_allocations",
    "contract_amendments", "discount_approvals", "credit_notes", "contract_renewals", "refunds",
    *DETAIL_SOURCES,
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
    """Trusted operator entry point. Use import_tenant_file for external callers."""
    return _import_file(engine, organization_id, table_name, filename, data,
                        dry_run=dry_run, column_mapping=column_mapping)


def import_tenant_file(engine, organization_id, token, table_name, filename, data, *,
                       dry_run=False, column_mapping=None):
    """Import for an authenticated, explicitly authorized tenant."""
    return _import_file(engine, organization_id, table_name, filename, data,
                        dry_run=dry_run, column_mapping=column_mapping,
                        authorize=lambda conn: require_import_access(conn, organization_id, token))


def list_tenant_imports(engine, organization_id, token, *, after=None, limit=50):
    """Return a stable bounded page of accepted and rejected import batches."""
    if type(limit) is not int or not 1 <= limit <= 100:
        raise ValueError("Import history page size must be between 1 and 100")
    if after is not None and (not isinstance(after, str) or not 1 <= len(after) <= 80):
        raise ValueError("Invalid import history cursor")
    batches = metadata.tables["data_imports"]
    query = (
        select(batches, import_batch_events.c.source_type, import_batch_events.c.occurred_at)
        .outerjoin(import_batch_events)
        .where(batches.c.organization_id == organization_id)
    )
    if after is not None:
        query = query.where(batches.c.reference > after)
    with engine.begin() as conn:
        require_import_access(conn, organization_id, token)
        rows = conn.execute(query.order_by(batches.c.reference).limit(limit + 1)).mappings().all()
    return {
        "items": [dict(row) for row in rows[:limit]],
        "next_cursor": rows[limit - 1]["reference"] if len(rows) > limit else None,
    }


def _import_file(engine, organization_id, table_name, filename, data, *,
                 dry_run, column_mapping, authorize=None, on_result=None, actor_kind=None):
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
        # Hold the organization lock through the outcome write. Acquire it
        # before the credential lock to match the demo reset lock order.
        owner = conn.scalar(select(org.c.id).where(org.c.id == organization_id).with_for_update())
        if authorize is not None:
            authorize(conn)
        if owner is None:
            raise ValueError("Unknown organization")
        if conn.scalar(select(batch.c.reference).where(
            batch.c.organization_id == organization_id, batch.c.reference == key
        )) is not None:
            return {"accepted": 0, "duplicate": True}

        evidence = {
            "organization_id": organization_id,
            "recorded_on": date.today(),
            "source_file": filename,
            "source_digest": digest,
            "source_row": 1,
        }

        def record_batch(reference, outcome):
            conn.execute(insert(batch).values(**evidence, reference=reference, status=outcome))
            conn.execute(insert(import_batch_events).values(
                organization_id=organization_id, batch_ref=reference, source_type=table_name,
                actor_kind=actor_kind or ("tenant_credential" if authorize is not None else "trusted_operator"),
                outcome=outcome,
            ))

        source_row = 1
        savepoint = conn.begin_nested()
        try:
            rows = parse_source(data, extension, column_mapping=column_mapping)
            if not rows:
                raise ValueError("File contains no records")
            if not dry_run:
                record_batch(key, "accepted")
            for row in rows:
                source_row = row["source_row"]
                _write_row(conn, organization_id, table_name, filename, digest, row)
                if not dry_run and table_name in {"customers", "contracts"}:
                    field = "customer_ref" if table_name == "customers" else "contract_ref"
                    conn.execute(insert(metadata.tables["import_foundation_rows"]).values(
                        organization_id=organization_id, batch_ref=key, source_row=source_row,
                        **{field: row["reference"]},
                    ))
        except (ValueError, DataError, IntegrityError) as error:
            savepoint.rollback()
            failure = error
        else:
            if dry_run:
                savepoint.rollback()
            else:
                savepoint.commit()

        if not dry_run and failure is not None:
            # Repeated failures preserve the original evidence. Corrected
            # dependencies can still make this same file importable later.
            rejected_key = f"rejected:{key}"
            already_rejected = conn.scalar(select(batch.c.reference).where(
                batch.c.organization_id == organization_id, batch.c.reference == rejected_key
            ))
            if already_rejected is None:
                record_batch(rejected_key, "rejected")
                errors = metadata.tables["import_validation_errors"]
                if isinstance(failure, SourceValidationError):
                    row_errors = [(error.source_row, error.code) for error in failure.row_errors]
                else:
                    code = "constraint_violation" if isinstance(failure, IntegrityError) else "invalid_source"
                    row_errors = [(source_row, code)]
                for line, code in row_errors:
                    evidence["source_row"] = line
                    reference = rejected_key if len(row_errors) == 1 else f"{rejected_key}:{line}"
                    conn.execute(insert(errors).values(
                        **evidence, reference=reference, batch_ref=rejected_key, status=code
                    ))

        if on_result is not None and not dry_run:
            on_result(conn, rejected_key if failure is not None else key, failure is None)

    if failure is not None:
        # Attach sanitized context for authorized interactive validation.
        failure.import_reference = None if dry_run else rejected_key
        failure.import_row = source_row
        raise failure
    return {"accepted": len(rows), "duplicate": False, "dry_run": dry_run}
