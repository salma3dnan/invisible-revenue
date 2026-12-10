"""Bounded workspace projections over financial and investigation records."""

import sqlalchemy as sa

from app.detection.schema import detection_findings as findings, detection_observations as observations, detection_runs as runs
from app.identity_schema import accounts
from app.workspace.access import ZERO
from app.workspace.reconciliation import net_amount
from app.workspace.exposure import confirmed_scopes, schedule_scope
from app.workspace.schema import events, metadata, recoveries, review


def page(conn, statement, offset, limit):
    rows = conn.execute(statement.offset(offset).limit(limit + 1)).mappings().all()
    return {"items": [dict(row) for row in rows[:limit]], "next_offset": offset + limit if len(rows) > limit else None}


def latest_run(conn, org):
    row = conn.execute(sa.select(runs).where(runs.c.organization_id == org)
                       .order_by(runs.c.detected_at.desc(), runs.c.run_id.desc()).limit(1)).mappings().one_or_none()
    return dict(row) if row else None


def finding_query(org, run_id, *, confirmed_only=False):
    status = findings.c.investigation_status
    priority = sa.case({"critical": 0, "high": 1, "medium": 2}, value=observations.c.priority, else_=3)
    columns = [
        findings.c.finding_id, findings.c.rule_code, findings.c.subject_table, findings.c.subject_reference,
        status, observations.c.priority, observations.c.classification, observations.c.discrepancy,
        observations.c.suspected_exposure, observations.c.expected_amount, observations.c.actual_amount, observations.c.run_id, observations.c.evidence,
        runs.c.reporting_date, runs.c.detected_at, review.c.confirmed_amount, accounts.c.email.label("assignee"),
        priority.label("priority_order"),
    ]
    statement = (
        sa.select(*columns)
        .select_from(observations.join(findings, (observations.c.organization_id == findings.c.organization_id)
                                      & (observations.c.finding_id == findings.c.finding_id))
                     .join(runs, (observations.c.organization_id == runs.c.organization_id)
                           & (observations.c.run_id == runs.c.run_id))
                     .outerjoin(review, (review.c.organization_id == findings.c.organization_id)
                                & (review.c.finding_id == findings.c.finding_id))
                     .outerjoin(accounts, accounts.c.id == review.c.assignee_id))
        .where(observations.c.organization_id == org)
    )
    if confirmed_only:
        statement = statement.where(review.c.confirmed_amount > ZERO,
                                    review.c.confirmed_run_id == observations.c.run_id)
        if not run_id:
            return statement.subquery()
    if run_id:
        return statement.where(observations.c.run_id == run_id).subquery()
    # Historical view uses only the most recent observation of each finding.
    history = statement.add_columns(sa.func.row_number().over(
        partition_by=findings.c.finding_id,
        order_by=(runs.c.detected_at.desc(), runs.c.run_id.desc())).label("sequence")).subquery()
    return sa.select(history).where(history.c.sequence == 1).subquery()


def overview(conn, org):
    run = latest_run(conn, org)
    current = finding_query(org, run["run_id"]) if run else None
    top = []
    categories = []
    suspect = ZERO
    if current is not None:
        claims = confirmed_scopes(conn, org)
        query = (sa.select(current).where(current.c.investigation_status.in_(("open", "in_review")))
                 .order_by(current.c.priority_order, current.c.suspected_exposure.desc(), current.c.finding_id))
        for row in conn.execute(query.execution_options(yield_per=250)).mappings():
            scope = schedule_scope(row["subject_table"], row["subject_reference"], row["evidence"])
            if row["suspected_exposure"] > ZERO and any(
                ref in claims and claims[ref] != row["run_id"] for ref in scope
            ):
                continue
            suspect += row["suspected_exposure"]
            if len(top) < 5:
                top.append(dict(row))
        categories = [dict(row) for row in conn.execute(
            sa.select(current.c.classification, sa.func.count().label("count"))
            .group_by(current.c.classification).order_by(current.c.classification)).mappings()]
    confirmed = conn.scalar(sa.select(sa.func.coalesce(sa.func.sum(review.c.confirmed_amount), ZERO))
                            .where(review.c.organization_id == org))
    recovered = conn.scalar(sa.select(sa.func.coalesce(sa.func.sum(net_amount(org)), ZERO))
                            .where(recoveries.c.organization_id == org))
    open_count = conn.scalar(sa.select(sa.func.count()).select_from(findings).where(
        findings.c.organization_id == org, findings.c.investigation_status.in_(("open", "in_review", "confirmed"))))
    activity = page(conn, activity_query(org), 0, 5)["items"]
    imports = metadata.tables["import_batch_events"]
    imported_on = conn.scalar(sa.select(sa.func.max(imports.c.occurred_at)).where(
        imports.c.organization_id == org, imports.c.outcome == "accepted"))
    summary = run["summary"] if run else {}
    return {
        "run": run, "suspected_exposure": suspect, "confirmed_exposure": confirmed, "verified_recovery": recovered,
        "outstanding_receivables": summary.get("outstanding_receivables") if run else None,
        "unallocated_cash": summary.get("variances_by_classification", {}).get("unallocated_cash", "0.00") if run else None,
        "open_investigations": open_count, "categories": categories, "priority_findings": top,
        "recent_activity": activity, "latest_import_at": imported_on,
    }


def activity_query(org, finding_id=None):
    statement = sa.select(events, accounts.c.email).join(accounts, accounts.c.id == events.c.actor_id).where(
        events.c.organization_id == org)
    if finding_id:
        statement = statement.where(events.c.finding_id == finding_id)
    return statement.order_by(events.c.id.desc())


def scoped_rows(name, org):
    table = metadata.tables[name]
    return table, sa.select(table).where(table.c.organization_id == org)


def related_query(org, kind, subject, relationship):
    customers, contracts, schedules, invoices, allocations, lines = (
        metadata.tables[name] for name in ("customers", "contracts", "billing_schedules", "invoices",
                                            "payment_allocations", "invoice_lines"))
    contract_ids = sa.select(contracts.c.reference).where(contracts.c.organization_id == org)
    if kind == "customers":
        contract_ids = contract_ids.where(contracts.c.customer_id == subject["id"])
    else:
        contract_ids = contract_ids.where(contracts.c.reference == subject["reference"])
    schedule_ids = sa.select(schedules.c.reference).where(schedules.c.organization_id == org,
                                                         schedules.c.contract_ref.in_(contract_ids))
    invoice_ids = sa.select(invoices.c.reference).where(invoices.c.organization_id == org,
                                                       invoices.c.contract_ref.in_(contract_ids))
    receipt_ids = sa.select(allocations.c.payment_ref).where(allocations.c.organization_id == org,
                                                           allocations.c.invoice_ref.in_(invoice_ids))
    if relationship == "findings":
        table = finding_query(org, None)
        return sa.select(table).where(sa.or_(
            sa.and_(table.c.subject_table == "billing_schedules", table.c.subject_reference.in_(schedule_ids)),
            sa.and_(table.c.subject_table == "invoices", table.c.subject_reference.in_(invoice_ids)),
            sa.and_(table.c.subject_table == "payments", table.c.subject_reference.in_(receipt_ids)),
        )).order_by(table.c.detected_at.desc(), table.c.finding_id)
    table, query = scoped_rows(relationship, org)
    if relationship == "customers" and kind == "contracts":
        condition = customers.c.id == subject["customer_id"]
    elif relationship == "contracts":
        condition = contracts.c.reference.in_(contract_ids)
    elif "contract_ref" in table.c:
        condition = table.c.contract_ref.in_(contract_ids)
    elif "schedule_ref" in table.c:
        condition = table.c.schedule_ref.in_(schedule_ids)
    elif "invoice_ref" in table.c:
        condition = table.c.invoice_ref.in_(invoice_ids)
    elif relationship == "payments" and kind == "customers":
        condition = table.c.customer_ref == subject["reference"]
    elif relationship == "payments":
        condition = table.c.reference.in_(receipt_ids)
    else:
        raise ValueError("Unsupported relationship")
    return query.where(condition).order_by(table.c.reference)
