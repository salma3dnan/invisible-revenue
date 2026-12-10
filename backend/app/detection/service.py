"""Authenticated run execution and evidence retrieval for one tenant."""

import hashlib
import json
from collections import defaultdict
from datetime import date, datetime, timezone
from decimal import Decimal

import sqlalchemy as sa

from app.detection.billing import Billing, detect_billing
from app.detection.model import SOURCE_TABLES, VERSION, Source, Snapshot, ZERO
from app.detection.payments import detect_payments
from app.detection.schema import detection_findings, detection_observations, detection_runs
from app.phase3_access import require_import_access
from app.phase3_schema import metadata


def _json_value(value):
    if isinstance(value, Decimal):
        return format(value, ".2f")
    if isinstance(value, date):
        return value.isoformat()
    raise TypeError(f"Cannot serialize {type(value).__name__}")


def encode(value):
    return json.dumps(value, default=_json_value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(value):
    return hashlib.sha256(encode(value).encode("utf-8")).hexdigest()


def _lock_tenant(conn, organization_id, token):
    if conn.dialect.name == "sqlite":
        conn.exec_driver_sql("BEGIN IMMEDIATE")
    organizations = metadata.tables["organizations"]
    conn.scalar(sa.select(organizations.c.id).where(organizations.c.id == organization_id).with_for_update())
    require_import_access(conn, organization_id, token)


def _read_snapshot(conn, organization_id, policy):
    source_rows = {}
    sources = {}
    for name in SOURCE_TABLES:
        table = metadata.tables[name]
        # The tenant is already verified and scoped. Surrogate owner IDs
        # must not change the digest of equivalent financial source data.
        columns = [column for column in table.c if column.name != "organization_id"]
        query = sa.select(*columns).where(
            table.c.organization_id == organization_id, table.c.recorded_on <= policy.as_of
        ).order_by(table.c.reference)
        source_rows[name] = [dict(row) for row in conn.execute(query).mappings()]
        sources[name] = [Source(name, row) for row in source_rows[name]]

    contracts = metadata.tables["contracts"]
    contract_refs = metadata.tables["contract_registry"]
    customer_refs = metadata.tables["customer_registry"]
    customer_links = dict(conn.execute(
        sa.select(contract_refs.c.reference, customer_refs.c.reference)
        .join(contracts, (contracts.c.id == contract_refs.c.source_id)
                         & (contracts.c.organization_id == contract_refs.c.organization_id))
        .outerjoin(customer_refs, (customer_refs.c.source_id == contracts.c.customer_id)
                                 & (customer_refs.c.organization_id == contract_refs.c.organization_id))
        .where(contract_refs.c.organization_id == organization_id)
        .order_by(contract_refs.c.reference)
    ).all())
    fingerprint = _digest({"source_rows": source_rows, "contract_customers": customer_links})
    return Snapshot(sources, customer_links), fingerprint


def _summary(findings, controls):
    categories = defaultdict(lambda: ZERO)
    counts = defaultdict(int)
    exposure = ZERO
    for finding in findings:
        counts[finding.module] += 1
        categories[finding.classification] += finding.discrepancy
        exposure += finding.exposure
    return json.loads(encode({
        "finding_count": len(findings), "findings_by_module": counts,
        "variances_by_classification": categories,
        "suspected_revenue_exposure": exposure, "verified_recovered_revenue": ZERO,
        **controls,
    }))


def _run_record(conn, organization_id, run_id):
    run = conn.execute(sa.select(detection_runs).where(
        detection_runs.c.organization_id == organization_id, detection_runs.c.run_id == run_id
    )).mappings().one_or_none()
    if run is None:
        raise LookupError("Detection run not found")
    return dict(run)


def _stored_run(conn, organization_id, run_id):
    run = _run_record(conn, organization_id, run_id)
    findings = detection_findings
    observations = detection_observations
    query = sa.select(
        findings.c.rule_code, findings.c.subject_table, findings.c.subject_reference,
        findings.c.investigation_status, findings.c.first_detected_at,
        *[column for column in observations.c if column.name not in ("organization_id", "run_id")],
    ).join_from(observations, findings).where(
        observations.c.organization_id == organization_id, observations.c.run_id == run_id
    ).order_by(findings.c.rule_code, findings.c.subject_table, findings.c.subject_reference)
    return {**run, "findings": [dict(row) for row in conn.execute(query).mappings()]}


def read_detection_run(engine, organization_id, token, run_id):
    with engine.begin() as conn:
        require_import_access(conn, organization_id, token)
        return _stored_run(conn, organization_id, run_id)


def run_detection(engine, organization_id, token, policy):
    """Persist an atomic, reproducible snapshot or return its existing run."""
    with engine.begin() as conn:
        _lock_tenant(conn, organization_id, token)
        return execute_detection(conn, organization_id, policy, include_findings=True)


def execute_detection(conn, organization_id, policy, *, include_findings=False):
    """Internal engine primitive. Caller authorizes and locks the organization."""
    stored = _stored_run if include_findings else _run_record
    snapshot, source_sha = _read_snapshot(conn, organization_id, policy)
    parameters = policy.serialized()
    run_id = _digest([organization_id, VERSION, parameters, source_sha])
    exists = conn.scalar(sa.select(detection_runs.c.run_id).where(
        detection_runs.c.organization_id == organization_id, detection_runs.c.run_id == run_id
    ))
    if exists:
        return {**stored(conn, organization_id, run_id), "reused": True}

    billing = Billing.from_snapshot(snapshot)
    payments, controls = detect_payments(snapshot, billing, policy)
    findings = [*detect_billing(snapshot, billing, policy), *payments]
    conn.execute(sa.insert(detection_runs).values(
        organization_id=organization_id, run_id=run_id, reporting_date=policy.as_of,
        rule_version=VERSION, source_sha256=source_sha, parameters=parameters,
        detected_at=datetime.now(timezone.utc),
        summary=_summary(findings, controls),
    ))
    _write_findings(conn, organization_id, run_id, findings)
    return {**stored(conn, organization_id, run_id), "reused": False}

def _write_findings(conn, organization_id, run_id, findings):
    existing = set(conn.scalars(sa.select(detection_findings.c.finding_id).where(
        detection_findings.c.organization_id == organization_id
    )))
    identities = []
    observations = []
    for finding in findings:
        payload = finding.payload()
        identity = _digest([finding.code, finding.subject.table, finding.subject.ref])
        if identity not in existing:
            identities.append({
                "organization_id": organization_id, "finding_id": identity, "rule_code": finding.code,
                "subject_table": finding.subject.table, "subject_reference": finding.subject.ref,
            })
            existing.add(identity)
        columns = ("classification", "currency", "expected_amount", "actual_amount",
                   "discrepancy", "suspected_exposure", "priority")
        observations.append({
            "organization_id": organization_id, "run_id": run_id, "finding_id": identity,
            **{key: payload.pop(key) for key in columns},
            "evidence": json.loads(encode(payload)),
        })
    if identities:
        conn.execute(sa.insert(detection_findings), identities)
    if observations:
        conn.execute(sa.insert(detection_observations), observations)
