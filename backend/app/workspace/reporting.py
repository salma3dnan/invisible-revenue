"""Freeze one financial report from stored evidence and recorded decisions."""
from collections import Counter, defaultdict

import sqlalchemy as sa
from fastapi import HTTPException

from app.detection.schema import detection_findings as findings, detection_runs as runs
from app.identity import aware
from app.workspace import queries
from app.workspace.access import ZERO
from app.workspace.exposure import schedule_scope
from app.workspace.schema import events, exposure_scopes, metadata, recoveries, review

MAX_ROWS = 2000
MAX_BYTES = 5 * 1024 * 1024
OPEN = {"open", "in_review", "confirmed"}


def bounded(conn, statement):
    rows = conn.execute(statement.limit(MAX_ROWS + 1)).mappings().all()
    if len(rows) > MAX_ROWS:
        raise HTTPException(413, f"This report exceeds {MAX_ROWS} rows in a section. Select a smaller scope.")
    return [dict(row) for row in rows]


def selected_run(conn, org, run_id):
    row = conn.execute(sa.select(runs).where(runs.c.organization_id == org,
                                           runs.c.run_id == run_id)).mappings().one_or_none()
    if row is None:
        raise HTTPException(404, "Detection run not found.")
    return dict(row)


def extract_run(run):
    if run is None:
        return None
    return {key: run[key] for key in ("run_id", "reporting_date", "rule_version", "source_sha256",
                                     "detected_at", "summary", "parameters")}


def case_status(org, cutoff):
    return (sa.select(events.c.detail["to"].as_string())
            .where(events.c.organization_id == org, events.c.finding_id == findings.c.finding_id,
                   events.c.action == "status_changed", events.c.occurred_at <= cutoff)
            .order_by(events.c.id.desc()).limit(1).scalar_subquery())


def source_projection(conn, org, cutoff):
    outcomes = metadata.tables["import_batch_events"]
    category = outcomes.c.outcome
    totals = conn.execute(sa.select(category, sa.func.count().label("count")).where(
        outcomes.c.organization_id == org, outcomes.c.occurred_at <= cutoff).group_by(category)).all()
    freshest = conn.scalar(sa.select(sa.func.max(outcomes.c.occurred_at)).where(
        outcomes.c.organization_id == org, outcomes.c.occurred_at <= cutoff, category == "accepted"))
    return {"outcomes": dict(totals), "latest_accepted_at": freshest}


def report(conn, org, name, *, run_id, comparison_id, finding_id, created):
    historical = run_id is not None
    run = selected_run(conn, org, run_id) if historical else queries.latest_run(conn, org)
    comparison = selected_run(conn, org, comparison_id) if comparison_id else None
    cutoff = aware(run["detected_at"]) if historical else created
    scope = (review.c.organization_id == org, review.c.confirmed_at <= cutoff)
    confirm_query = sa.select(review.c.finding_id, review.c.confirmed_at, review.c.confirmed_run_id,
                              review.c.confirmed_amount).where(*scope)
    if finding_id:
        confirm_query = confirm_query.where(review.c.finding_id == finding_id)
    confirmed = bounded(conn, confirm_query.order_by(review.c.finding_id))
    claims = dict(conn.execute(sa.select(exposure_scopes.c.schedule_ref, review.c.confirmed_run_id)
                               .join_from(exposure_scopes, review).where(*scope)).all())
    recovery_query = sa.select(recoveries).join_from(recoveries, review,
        (recoveries.c.organization_id == review.c.organization_id) & (recoveries.c.finding_id == review.c.finding_id)
    ).where(*scope, recoveries.c.verified_at <= cutoff)
    if finding_id:
        recovery_query = recovery_query.where(recoveries.c.finding_id == finding_id)
    settlements = bounded(conn, recovery_query.order_by(recoveries.c.id))
    findings_rows = []
    groups = {key: Counter() for key in ("module", "classification", "priority", "status")}
    departments = defaultdict(lambda: ZERO)
    if run:
        projection = queries.finding_query(org, run["run_id"])
        status = sa.func.coalesce(case_status(org, cutoff), "open") if historical else findings.c.investigation_status
        source = sa.select(projection, findings.c.first_detected_at, status.label("status")).join(
            findings, (findings.c.organization_id == org) & (findings.c.finding_id == projection.c.finding_id))
        if finding_id:
            source = source.where(projection.c.finding_id == finding_id)
        findings_rows = bounded(conn, source.order_by(projection.c.finding_id))
        for row in findings_rows:
            scope_refs = schedule_scope(row["subject_table"], row["subject_reference"], row["evidence"])
            original = row["suspected_exposure"]
            overlaps = any(ref in claims and claims[ref] != run["run_id"] for ref in scope_refs)
            row["report_exposure"] = original if row["status"] in {"open", "in_review"} and not overlaps else ZERO
            row["module"] = row["rule_code"].split(".")[0]
            row["age_days"] = max(0, (cutoff.date() - aware(row["first_detected_at"]).date()).days)
            # These Phase 7 fields represent live state. The frozen report uses the audit cutoff.
            for key in ("investigation_status", "confirmed_amount", "assignee", "priority_order"):
                row.pop(key, None)
            evidence = row["evidence"]
            department = evidence.get("calculation_inputs", {}).get("department") or "Unattributed"
            row["department"] = str(department)
            departments[row["department"]] += row["report_exposure"]
            for key in groups:
                groups[key][row[key]] += 1
    if finding_id and not findings_rows:
        raise HTTPException(404, "Investigation observation not found in the selected run.")
    total_confirmed = sum((row["confirmed_amount"] for row in confirmed), ZERO)
    verified = sum((row["amount"] for row in settlements), ZERO)
    control = run["summary"] if run else {}
    variances = control.get("variances_by_classification", {})
    return {
        "version": 1, "organization": name, "created_at": created, "cutoff": cutoff,
        "scope": "dossier" if finding_id else "organization",
        "basis": "historical" if historical else "current",
        "run": extract_run(run), "comparison": extract_run(comparison),
        "totals": {
            "suspected_exposure": sum((row["report_exposure"] for row in findings_rows), ZERO),
            "confirmed_exposure": total_confirmed, "verified_recovery": verified,
            "remaining_recoverable": total_confirmed - verified,
            "outstanding_receivables": None if not run or finding_id else control["outstanding_receivables"],
            "unallocated_cash": None if not run or finding_id else variances.get("unallocated_cash", "0.00"),
            "payment_reconciliation_exceptions": sum(
                row["module"] == "D" and row["classification"] not in {"unallocated_cash", "outstanding_receivable"}
                for row in findings_rows),
            "open_investigations_in_run": sum(row["status"] in OPEN for row in findings_rows),
        },
        "groups": {key: dict(counts) for key, counts in groups.items()},
        "department_exposure": dict(departments),
        "findings": findings_rows, "confirmations": confirmed, "settlements": settlements,
        "import_quality": source_projection(conn, org, cutoff),
    }
