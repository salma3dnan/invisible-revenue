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
                conn.execute(delete(table).where(table.c.customer_id.in_(select(metadata.tables["customers"].c.id).where(metadata.tables["customers"].c.organization_id.in_(ids)))))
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
        batch = metadata.tables["data_imports"]
        errors = metadata.tables["import_validation_errors"]
        rejected = conn.execute(select(batch).where(batch.c.status == "rejected", batch.c.organization_id == a)).one()
        error = conn.execute(select(errors).where(errors.c.organization_id == a)).one()
        assert rejected.source_file == "invalid.csv"
        assert error.batch_ref == rejected.reference
        assert error.source_row == 3
        assert error.status == "constraint_violation"
        assert conn.scalar(select(func.count()).select_from(batch).where(batch.c.source_file == "preview.csv")) == 0
    print("PostgreSQL concurrent duplicate, tenant-scoped batch, rollback and dry-run checks passed")

def test_full_postgres_dataset(database,tmp_path):
    import csv
    import hashlib
    import json
    from app.phase3_generate import generate
    engine,(tenant,other)=database
    counts,labels=generate(tmp_path/"first")
    assert generate(tmp_path/"second")== (counts,labels)
    report={"counts":{},"sha256":{},"totals":{},"ground_truth_count":labels}
    for name,count in counts.items():
        filename=name+".csv"
        data=(tmp_path/"first"/filename).read_bytes()
        assert data==(tmp_path/"second"/filename).read_bytes()
        report["sha256"][name]=hashlib.sha256(data).hexdigest()
        assert import_file(engine,tenant,name,filename,data,dry_run=True)["accepted"]==count
        assert import_file(engine,tenant,name,filename,data)["accepted"]==count
        assert import_file(engine,tenant,name,filename,data)["duplicate"]
        table=metadata.tables[name]
        scope=(table.c.organization_id==tenant) if "organization_id" in table.c else table.c.customer_id.in_(select(metadata.tables["customers"].c.id).where(metadata.tables["customers"].c.organization_id==tenant))
        with engine.connect() as conn:
            actual=conn.scalar(select(func.count()).select_from(table).where(scope))
            assert actual==count
            report["counts"][name]=actual
            if "amount" in table.c:
                with (tmp_path/"first"/filename).open() as source:
                    expected=sum((Decimal(row["amount"]) for row in csv.DictReader(source)),Decimal("0"))
                stored=conn.scalar(select(func.sum(table.c.amount)).where(scope))
                assert stored==expected
                report["totals"][name]=str(stored)
    totals = {name: Decimal(amount) for name, amount in report["totals"].items()}
    assert totals["invoices"] == totals["invoice_lines"]
    assert totals["payments"] - totals["payment_allocations"] == Decimal("1125.00")
    assert totals["invoices"] - totals["payment_allocations"] == Decimal("3000.00")
    invoices = metadata.tables["invoices"]
    lines = metadata.tables["invoice_lines"]
    payments = metadata.tables["payments"]
    allocations = metadata.tables["payment_allocations"]
    with engine.connect() as conn:
        for parent, child, link in ((invoices, lines, lines.c.invoice_ref),
                                    (payments, allocations, allocations.c.payment_ref)):
            statement = (
                select(parent.c.reference, parent.c.amount, func.sum(child.c.amount))
                .outerjoin(child, (child.c.organization_id == parent.c.organization_id) &
                           (link == parent.c.reference))
                .where(parent.c.organization_id == tenant)
                .group_by(parent.c.reference, parent.c.amount)
            )
            for reference, parent_amount, child_total in conn.execute(statement):
                expected_difference = (
                    Decimal("75.00") if parent is payments and reference.endswith("-08")
                    and int(reference[1:5]) % 50 == 0 else Decimal("0.00")
                )
                assert parent_amount - child_total == expected_difference
    truth=(tmp_path/"first"/"ground_truth.json").read_bytes()
    assert truth==(tmp_path/"second"/"ground_truth.json").read_bytes()
    report["ground_truth_sha256"]=hashlib.sha256(truth).hexdigest()
    _assert_anomaly_evidence(engine, tenant, json.loads(truth))
    print("PHASE3_POSTGRES_EVIDENCE "+json.dumps(report,sort_keys=True))


def _assert_anomaly_evidence(engine, tenant, truth):
    from sqlalchemy import text

    # Reconcile source controls without feeding ground truth into the queries.
    statement = text("""
        WITH scheduled AS (
            SELECT s.organization_id, s.reference, s.amount,
                   t.grace_until, d.status AS delivery_status
            FROM billing_schedules s
            JOIN billing_terms t ON (t.organization_id, t.schedule_ref) =
                                    (s.organization_id, s.reference)
            JOIN service_deliveries d ON (d.organization_id, d.schedule_ref) =
                                         (s.organization_id, s.reference)
            WHERE s.organization_id = :tenant
        ), billed AS (
            SELECT l.schedule_ref, sum(l.amount) AS amount,
                   count(DISTINCT l.invoice_ref) AS invoice_count,
                   coalesce(sum(x.amount), 0) AS discounts
            FROM invoice_lines l
            LEFT JOIN invoice_discounts x ON (x.organization_id, x.invoice_ref) =
                                              (l.organization_id, l.invoice_ref)
            WHERE l.organization_id = :tenant
            GROUP BY l.schedule_ref
        )
        SELECT 'missing_invoice' AS scenario, s.reference
        FROM scheduled s LEFT JOIN billed b ON b.schedule_ref = s.reference
        WHERE s.delivery_status = 'completed' AND s.grace_until <= DATE '2025-12-31'
              AND b.schedule_ref IS NULL
        UNION ALL
        SELECT 'billing_grace_period', s.reference
        FROM scheduled s LEFT JOIN billed b ON b.schedule_ref = s.reference
        WHERE s.delivery_status = 'completed' AND s.grace_until > DATE '2025-12-31'
              AND b.schedule_ref IS NULL
        UNION ALL
        SELECT 'underbilling', s.reference
        FROM scheduled s JOIN billed b ON b.schedule_ref = s.reference
        WHERE s.amount > b.amount AND b.discounts = 0
        UNION ALL
        SELECT 'milestone_split_invoicing', s.reference
        FROM scheduled s JOIN billed b ON b.schedule_ref = s.reference
        WHERE s.amount = b.amount AND b.invoice_count > 1
        UNION ALL
        SELECT CASE WHEN a.reference IS NULL THEN 'unauthorized_discount' ELSE 'approved_discount' END,
               l.schedule_ref
        FROM invoice_discounts x
        JOIN invoices i ON (i.organization_id, i.reference) = (x.organization_id, x.invoice_ref)
        JOIN invoice_lines l ON (l.organization_id, l.invoice_ref) = (i.organization_id, i.reference)
        LEFT JOIN discount_approvals a ON (a.organization_id, a.contract_ref, a.recorded_on, a.amount) =
                                           (i.organization_id, i.contract_ref, i.recorded_on, x.amount)
                                       AND a.status = 'approved'
        WHERE x.organization_id = :tenant
        UNION ALL
        SELECT 'unallocated_payment_balance', p.reference
        FROM payments p
        LEFT JOIN payment_allocations a ON (p.organization_id, p.reference) =
                                            (a.organization_id, a.payment_ref)
        WHERE p.organization_id = :tenant
        GROUP BY p.organization_id, p.reference, p.amount
        HAVING p.amount > coalesce(sum(a.amount), 0)
        UNION ALL
        SELECT 'approved_cancellation', d.schedule_ref
        FROM service_cancellations c
        JOIN service_deliveries d ON (d.organization_id, d.reference) = (c.organization_id, c.delivery_ref)
        WHERE c.organization_id = :tenant AND c.status = 'approved' AND d.status = 'cancelled'
        UNION ALL
        SELECT 'approved_amendment', s.reference
        FROM scheduled s
        JOIN billing_schedules b ON (b.organization_id, b.reference) = (s.organization_id, s.reference)
        JOIN contract_amendments a ON (a.organization_id, a.contract_ref, a.recorded_on, a.amount) =
                                      (b.organization_id, b.contract_ref, b.recorded_on, b.amount)
        WHERE a.status = 'approved'
        UNION ALL
        SELECT 'approved_credit_note', l.schedule_ref
        FROM credit_notes c
        JOIN invoice_lines l ON (l.organization_id, l.invoice_ref) = (c.organization_id, c.invoice_ref)
        JOIN invoices i ON (i.organization_id, i.reference) = (c.organization_id, c.invoice_ref)
        JOIN payment_allocations a ON (a.organization_id, a.invoice_ref) = (i.organization_id, i.reference)
        WHERE c.organization_id = :tenant AND c.status = 'approved' AND i.amount = a.amount + c.amount
        UNION ALL
        SELECT 'valid_payment_arrangement', l.schedule_ref
        FROM payment_arrangements p
        JOIN invoice_lines l ON (l.organization_id, l.invoice_ref) = (p.organization_id, p.invoice_ref)
        JOIN invoices i ON (i.organization_id, i.reference) = (p.organization_id, p.invoice_ref)
        JOIN payment_allocations a ON (a.organization_id, a.invoice_ref) = (i.organization_id, i.reference)
        WHERE p.organization_id = :tenant AND p.status = 'approved'
              AND i.amount = a.amount + p.amount AND p.installment_due_on >= p.approved_on
    """)
    with engine.connect() as conn:
        actual = conn.execute(statement, {"tenant": tenant}).all()
    assert sorted(actual) == sorted((row["scenario"], row["reference"]) for row in truth)



def test_foundation_registry_rejects_foreign_organization(database):
    from sqlalchemy import update

    engine, (owner, outsider) = database
    customers = metadata.tables["customers"]
    contracts = metadata.tables["contracts"]
    with engine.begin() as conn:
        customer = conn.scalar(insert(customers).values(
            organization_id=owner, reference="OWN", name="Owner customer",
        ).returning(customers.c.id))
        outsider_customer = conn.scalar(insert(customers).values(
            organization_id=outsider, reference="OTHER", name="Other customer",
        ).returning(customers.c.id))
        contract = conn.scalar(insert(contracts).values(
            customer_id=customer, organization_id=owner, reference=f"REGISTRY-{owner}", amount=10, currency="MYR",
        ).returning(contracts.c.id))
        for table_name, source in (("customer_registry", customer), ("contract_registry", contract)):
            registry = metadata.tables[table_name]
            with pytest.raises(IntegrityError), conn.begin_nested():
                conn.execute(insert(registry).values(
                    organization_id=outsider, reference="WRONG", source_id=source,
                ))
            conn.execute(insert(registry).values(
                organization_id=owner, reference="RIGHT", source_id=source,
            ))
        with pytest.raises(IntegrityError), conn.begin_nested():
            conn.execute(update(customers).where(customers.c.id == customer).values(organization_id=outsider))
        with pytest.raises(IntegrityError), conn.begin_nested():
            conn.execute(update(contracts).where(contracts.c.id == contract).values(customer_id=outsider_customer))


def test_contract_references_are_scoped_and_customer_owner_is_enforced(database):
    engine, (first, second) = database
    customers = b"reference,name\nC-SHARED,Fictional customer\n"
    contracts = b"reference,customer_ref,amount,currency\nK-SHARED,C-SHARED,120.00,MYR\n"
    for owner in (first, second):
        assert import_file(engine, owner, "customers", "customers.csv", customers)["accepted"] == 1
        assert import_file(engine, owner, "contracts", "contracts.csv", contracts)["accepted"] == 1

    customer_table = metadata.tables["customers"]
    contract_table = metadata.tables["contracts"]
    with engine.begin() as conn:
        stored_owners = conn.scalars(
            select(contract_table.c.organization_id).where(contract_table.c.reference == "K-SHARED")
        )
        assert set(stored_owners) == {first, second}
        foreign_customer = conn.scalar(
            select(customer_table.c.id).where(customer_table.c.organization_id == second)
        )
        with pytest.raises(IntegrityError), conn.begin_nested():
            conn.execute(insert(contract_table).values(
                organization_id=first, customer_id=foreign_customer,
                reference="FORGED", amount=100, currency="MYR",
            ))


def test_tenant_import_credentials_and_history(database):
    from datetime import datetime, timedelta, timezone

    from sqlalchemy import update

    from app.phase3_access import issue_import_token
    from app.phase3_import import import_tenant_file, list_tenant_imports

    engine, (first, second) = database
    token = issue_import_token(engine, first, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))
    data = b"reference,name\nC-AUTH,Authorized customer\n"

    with pytest.raises(PermissionError):
        import_tenant_file(engine, first, None, "customers", "source.csv", data)
    with pytest.raises(PermissionError):
        import_tenant_file(engine, second, token, "customers", "source.csv", data)
    with pytest.raises(PermissionError):
        list_tenant_imports(engine, second, token)
    assert import_tenant_file(engine, first, token, "customers", "source.csv", data)["accepted"] == 1
    assert import_tenant_file(
        engine, first, token, "customers", "second.csv",
        b"reference,name\nC-SECOND,Second customer\n",
    )["accepted"] == 1
    first_page = list_tenant_imports(engine, first, token, limit=1)
    assert len(first_page["items"]) == 1
    assert first_page["next_cursor"]
    second_page = list_tenant_imports(engine, first, token, limit=1, after=first_page["next_cursor"])
    assert len(second_page["items"]) == 1
    assert second_page["items"][0]["reference"] != first_page["items"][0]["reference"]
    assert second_page["next_cursor"] is None
    assert first_page["items"][0]["source_type"] == "customers"
    assert first_page["items"][0]["occurred_at"].tzinfo is not None

    lineage = metadata.tables["import_foundation_rows"]
    with engine.connect() as conn:
        records = conn.execute(select(lineage).where(lineage.c.organization_id == first)).all()
        assert {record.batch_ref for record in records} == {
            first_page["items"][0]["reference"], second_page["items"][0]["reference"],
        }
        assert {(record.source_row, record.customer_ref) for record in records} == {
            (2, "C-AUTH"), (2, "C-SECOND"),
        }
    credentials = metadata.tables["import_credentials"]
    with engine.begin() as conn:
        conn.execute(update(credentials).where(credentials.c.organization_id == first).values(
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        ))
    with pytest.raises(PermissionError):
        list_tenant_imports(engine, first, token)
    revoked = issue_import_token(engine, first, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))
    with engine.begin() as conn:
        conn.execute(update(credentials).where(credentials.c.organization_id == first).values(
            revoked_at=datetime.now(timezone.utc),
        ))
    with pytest.raises(PermissionError):
        list_tenant_imports(engine, first, revoked)


def test_demo_seed_reset_and_reseed(database):
    from app.phase3_seed import create_demo, reset_demo, seed_demo

    engine, (ordinary, _) = database
    demo = create_demo(engine, seed=2026, customers=2, contracts=3)
    organizations = metadata.tables["organizations"]
    customers = metadata.tables["customers"]
    demos = metadata.tables["demo_tenants"]
    try:
        with pytest.raises(ValueError, match="not a managed synthetic demo"):
            reset_demo(engine, ordinary)
        first = seed_demo(engine, demo)
        assert first["customers"]["accepted"] == 2
        assert first["contracts"]["accepted"] == 3
        assert all(result["duplicate"] for result in seed_demo(engine, demo).values())
        reset_demo(engine, demo)
        with engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(customers).where(
                customers.c.organization_id == demo
            )) == 0
        assert seed_demo(engine, demo) == first
        from datetime import datetime, timedelta, timezone

        from app.phase3_access import issue_import_token
        from app.phase3_quality import report_tenant_quality

        token = issue_import_token(engine, demo, expires_at=datetime.now(timezone.utc) + timedelta(hours=1))
        with pytest.raises(PermissionError):
            report_tenant_quality(engine, ordinary, token)
        report = report_tenant_quality(engine, demo, token)
        assert report["accepted_imports"] == len(first)
        assert report["rejected_imports"] == 0
        assert report["invoice_lines"]["balance"] == Decimal("0.00")
        assert report["payment_allocations"]["balance"] == Decimal("75.00")
    finally:
        reset_demo(engine, demo)
        with engine.begin() as conn:
            conn.execute(delete(demos).where(demos.c.organization_id == demo))
            conn.execute(delete(organizations).where(organizations.c.id == demo))


def test_department_roles_and_identities_are_organization_scoped(database):
    from datetime import date

    engine, (first, second) = database
    detail = {
        "recorded_on": date(2025, 1, 1), "status": "active",
        "source_file": "directory.csv", "source_row": 2, "source_digest": "0" * 64,
    }
    with engine.begin() as conn:
        conn.execute(insert(metadata.tables["roles"]).values(
            organization_id=first, reference="analyst", **detail,
        ))
        conn.execute(insert(metadata.tables["role_permissions"]).values(
            organization_id=first, role_ref="analyst", permission="import:read",
        ))
        conn.execute(insert(metadata.tables["users"]).values(
            organization_id=first, reference="demo-user", role_ref="analyst", **detail,
        ))
        conn.execute(insert(metadata.tables["departments"]).values(
            organization_id=second, reference="operations", **detail,
        ))
        profiles = metadata.tables["user_profiles"]
        user = {"organization_id": first, "user_ref": "demo-user",
                "identity_issuer": "synthetic", "identity_subject": "profile-one"}
        with pytest.raises(IntegrityError), conn.begin_nested():
            conn.execute(insert(profiles).values(**user, department_ref="operations"))
        conn.execute(insert(profiles).values(**user))


def test_mapped_excel_dry_run_and_import(database):
    from io import BytesIO

    from openpyxl import Workbook

    engine, (owner, _) = database
    book = Workbook()
    book.active.append(["Customer code", "Legal name"])
    book.active.append(["XLS-C1", "Fictional Excel Customer Sdn Bhd"])
    contents = BytesIO()
    book.save(contents)
    mapping = {"Customer code": "reference", "Legal name": "name"}
    for dry_run in (True, False):
        result = import_file(
            engine, owner, "customers", "customers.xlsx", contents.getvalue(),
            dry_run=dry_run, column_mapping=mapping,
        )
        assert result["accepted"] == 1
        customers = metadata.tables["customers"]
        with engine.connect() as conn:
            assert conn.scalar(select(func.count()).select_from(customers).where(
                customers.c.organization_id == owner, customers.c.reference == "XLS-C1",
            )) == int(not dry_run)
