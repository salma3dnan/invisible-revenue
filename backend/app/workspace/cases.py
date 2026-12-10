"""Evidence reading, investigation transitions and recovery verification."""

from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, insert, select, update

from app.detection.billing import ISSUED
from app.detection.model import SOURCE_TABLES
from app.detection.schema import detection_findings as findings, detection_observations as observations, detection_runs as runs
from app.identity import aware, now
from app.identity_schema import accounts, memberships
from app.workspace.access import ZERO, audit
from app.workspace.exposure import register_claim
from app.workspace.reconciliation import net_amount
from app.workspace.schema import corrections, events, metadata, recoveries, review

TRANSITIONS = {
    "open": ("in_review",),
    "in_review": ("confirmed", "dismissed"),
    "confirmed": ("closed",),
    "dismissed": ("in_review",),
    "closed": (),
}
DOCUMENT_TABLES = {*SOURCE_TABLES, "customers", "contracts", "contract_renewals"}
ACTIVE_ALLOCATIONS = ("allocated", "posted", "applied")
RECEIVED = ("received", "posted", "cleared", "installment_received")


def record(conn, organization_id, source, reference):
    if source not in DOCUMENT_TABLES:
        raise HTTPException(404, "Source record not found.")
    table = metadata.tables[source]
    row = conn.execute(select(table).where(table.c.organization_id == organization_id,
                                           table.c.reference == reference)).mappings().one_or_none()
    if row is None:
        raise HTTPException(404, "Source record not found.")
    return {key: value for key, value in row.items() if key != "organization_id"}


def case_row(conn, organization_id, finding_id, *, lock=False):
    query = select(findings).where(findings.c.organization_id == organization_id, findings.c.finding_id == finding_id)
    row = conn.execute(query.with_for_update() if lock else query).mappings().one_or_none()
    if row is None:
        raise HTTPException(404, "Investigation not found.")
    return dict(row)


def observation(conn, organization_id, finding_id, run_id=None):
    statement = (
        select(observations, runs.c.detected_at, runs.c.reporting_date, runs.c.rule_version)
        .join(runs, (runs.c.organization_id == observations.c.organization_id)
              & (runs.c.run_id == observations.c.run_id))
        .where(observations.c.organization_id == organization_id, observations.c.finding_id == finding_id)
        .order_by(runs.c.detected_at.desc(), runs.c.run_id.desc()).limit(1)
    )
    if run_id:
        statement = statement.where(observations.c.run_id == run_id)
    result = conn.execute(statement).mappings().one_or_none()
    if result is None:
        raise HTTPException(404, "Evidence observation not found.")
    return dict(result)


def case_related(conn, organization_id, case, observed):
    table, reference = case["subject_table"], case["subject_reference"]
    subject = record(conn, organization_id, table, reference)
    contract_ref = subject.get("contract_ref")
    customer_ref = subject.get("customer_ref")
    if table == "payment_allocations":
        payment = record(conn, organization_id, "payments", subject["payment_ref"])
        customer_ref = payment["customer_ref"]
    if contract_ref is None:
        for item in observed["evidence"].get("source_references", []):
            if item["table"] in {"billing_schedules", "invoices"}:
                try:
                    contract_ref = record(conn, organization_id, item["table"], item["reference"]).get("contract_ref")
                except HTTPException:
                    continue
                if contract_ref:
                    break
    contract = record(conn, organization_id, "contracts", contract_ref) if contract_ref else None
    customers = metadata.tables["customers"]
    customer = None
    if contract or customer_ref:
        target = customers.c.id == contract["customer_id"] if contract else customers.c.reference == customer_ref
        customer = conn.execute(select(customers.c.name, customers.c.reference).where(
            customers.c.organization_id == organization_id, target)).mappings().one_or_none()
    department = None
    if contract_ref:
        links, profiles = metadata.tables["contract_departments"], metadata.tables["department_profiles"]
        department = conn.scalar(select(profiles.c.name).join(
            links, (links.c.organization_id == profiles.c.organization_id)
            & (links.c.department_ref == profiles.c.department_ref)).where(
            links.c.organization_id == organization_id, links.c.contract_ref == contract_ref))
    return {"contract": contract, "customer": dict(customer) if customer else None, "department": department}


def dossier(conn, organization_id, finding_id, run_id=None):
    case = case_row(conn, organization_id, finding_id)
    observed = observation(conn, organization_id, finding_id, run_id)
    reviewers = conn.execute(select(accounts.c.id, accounts.c.email).join(
        memberships, memberships.c.account_id == accounts.c.id).where(
        memberships.c.organization_id == organization_id).order_by(accounts.c.id).limit(100)).mappings()
    case_review = conn.execute(select(review).where(review.c.organization_id == organization_id,
                                                    review.c.finding_id == finding_id)).mappings().one_or_none()
    history = (
        select(events.c.id, events.c.action, events.c.detail, events.c.occurred_at, accounts.c.email)
        .join(accounts, accounts.c.id == events.c.actor_id)
        .where(events.c.organization_id == organization_id, events.c.finding_id == finding_id)
        .order_by(events.c.id.desc()).limit(20)
    )
    def case_items(table):
        columns = (table, net_amount(organization_id)) if table is recoveries else (table,)
        return [dict(row) for row in conn.execute(select(*columns).where(
            table.c.organization_id == organization_id, table.c.finding_id == finding_id)
            .order_by(table.c.id.desc()).limit(20)).mappings()]

    observed_runs = conn.execute(select(runs.c.run_id, runs.c.reporting_date, runs.c.detected_at)
                                 .join(observations, (observations.c.organization_id == runs.c.organization_id)
                                       & (observations.c.run_id == runs.c.run_id))
                                 .where(runs.c.organization_id == organization_id, observations.c.finding_id == finding_id)
                                 .order_by(runs.c.detected_at.desc(), runs.c.run_id.desc()).limit(20)).mappings()
    return {
        "case": case, "observation": observed, "related": case_related(conn, organization_id, case, observed),
        "review": dict(case_review) if case_review else None, "reviewers": [dict(row) for row in reviewers],
        "events": [dict(row) for row in conn.execute(history).mappings()],
        "corrections": case_items(corrections), "recoveries": case_items(recoveries),
        "observations": [dict(row) for row in observed_runs],
        "verified_total": total_recovered(conn, organization_id, finding_id),
        "transitions": TRANSITIONS[case["investigation_status"]],
    }


def update_review(conn, organization_id, finding_id, values):
    scope = (review.c.organization_id == organization_id, review.c.finding_id == finding_id)
    if conn.scalar(select(review.c.finding_id).where(*scope)):
        conn.execute(update(review).where(*scope).values(**values))
    else:
        conn.execute(insert(review).values(organization_id=organization_id, finding_id=finding_id, **values))


def transition(conn, organization_id, case, actor_id, status, reason, run_id, confirmed_amount):
    previous = case["investigation_status"]
    finding_id = case["finding_id"]
    if status not in TRANSITIONS[previous]:
        raise HTTPException(409, "This investigation status transition is unavailable.")
    detail = {"from": previous, "to": status, "reason": reason}
    if status == "confirmed":
        observed = observation(conn, organization_id, finding_id)
        if observed["run_id"] != run_id:
            raise HTTPException(409, "Review the latest evidence before confirming.")
        if confirmed_amount is None or confirmed_amount > observed["suspected_exposure"]:
            raise HTTPException(422, "Confirmed amount must be within the observed exposure.")
        if observed["suspected_exposure"] > ZERO and confirmed_amount == ZERO:
            raise HTTPException(422, "Enter the supported amount or dismiss the exposure.")
        update_review(conn, organization_id, finding_id, {
            "confirmed_amount": confirmed_amount, "confirmed_at": now(), "confirmed_run_id": run_id,
        })
        if confirmed_amount > ZERO:
            register_claim(conn, organization_id, finding_id, case, observed)
        detail.update({"amount": str(confirmed_amount), "run_id": run_id})
    conn.execute(update(findings).where(findings.c.organization_id == organization_id,
                                        findings.c.finding_id == finding_id).values(investigation_status=status))
    audit(conn, organization_id, actor_id, "status_changed", detail, finding_id)


def total_recovered(conn, organization_id, finding_id):
    return conn.scalar(select(func.coalesce(func.sum(net_amount(organization_id)), ZERO)).where(
        recoveries.c.organization_id == organization_id, recoveries.c.finding_id == finding_id))


def correction_invoice(conn, organization_id, case, case_review, reference):
    invoice = record(conn, organization_id, "invoices", reference)
    if not case_review or not case_review["confirmed_amount"]:
        raise HTTPException(409, "Confirm supported revenue exposure before linking a corrective invoice.")
    observed = observation(conn, organization_id, case["finding_id"], case_review["confirmed_run_id"])
    related = case_related(conn, organization_id, case, observed)
    contract = related["contract"]
    original_invoices = {source["reference"] for source in observed["evidence"]["source_references"]
                         if source["table"] == "invoices"}
    if (not contract or invoice["contract_ref"] != contract["reference"] or reference in original_invoices
            or reference == case["subject_reference"] or invoice["status"] not in ISSUED
            or not aware(case_review["confirmed_at"]).date() <= invoice["recorded_on"] <= now().date()):
        raise HTTPException(422, "Use a distinct issued invoice on the case contract dated after confirmation.")
    lines = metadata.tables["invoice_lines"]
    actual = conn.execute(select(lines.c.schedule_ref, lines.c.amount)
                          .where(lines.c.organization_id == organization_id, lines.c.invoice_ref == reference,
                                 lines.c.status.in_(ISSUED), lines.c.recorded_on <= now().date())).all()
    schedules = {source["reference"] for source in observed["evidence"]["source_references"]
                 if source["table"] == "billing_schedules"}
    if case["subject_table"] == "invoices":
        schedules.update(conn.scalars(select(lines.c.schedule_ref).where(
            lines.c.organization_id == organization_id, lines.c.invoice_ref == case["subject_reference"])))
    if (not actual or sum((line.amount for line in actual), ZERO) != invoice["amount"]
            or any(line.schedule_ref not in schedules for line in actual)):
        raise HTTPException(422, "Corrective invoice lines must match the case billing schedules and invoice total.")
    return invoice, related


def verify_recovery(conn, organization_id, case, actor_id, correction_id, allocation_ref, reason):
    finding_id = case["finding_id"]
    case_review = conn.execute(select(review).where(review.c.organization_id == organization_id,
                                                    review.c.finding_id == finding_id)).mappings().one_or_none()
    if case["investigation_status"] != "confirmed" or not case_review or not case_review["confirmed_amount"]:
        raise HTTPException(409, "Only confirmed revenue exposure can be recovered.")
    action = conn.execute(select(corrections).where(corrections.c.organization_id == organization_id,
        corrections.c.finding_id == finding_id, corrections.c.id == correction_id)).mappings().one_or_none()
    if action is None or not action["invoice_ref"]:
        raise HTTPException(422, "Select a corrective action with a documented invoice.")
    invoice, related = correction_invoice(conn, organization_id, case, case_review, action["invoice_ref"])
    allocation = record(conn, organization_id, "payment_allocations", allocation_ref)
    receipt = record(conn, organization_id, "payments", allocation["payment_ref"])
    if (allocation["invoice_ref"] != invoice["reference"] or allocation["status"] not in ACTIVE_ALLOCATIONS
            or receipt["status"] not in RECEIVED or related["customer"] is None
            or receipt["customer_ref"] != related["customer"]["reference"]
            or not invoice["recorded_on"] <= receipt["recorded_on"] <= allocation["recorded_on"] <= now().date()
            or allocation["amount"] <= ZERO):
        raise HTTPException(422, "The receipt and allocation must settle the corrective invoice for the case customer.")
    if conn.scalar(select(recoveries.c.id).where(recoveries.c.organization_id == organization_id,
                                                recoveries.c.allocation_ref == allocation_ref)):
        raise HTTPException(409, "This allocation has already been used for verified recovery.")

    allocations, refunds, credits, payments = (metadata.tables[name] for name in
        ("payment_allocations", "refunds", "credit_notes", "payments"))

    def total(table, *conditions):
        return conn.scalar(select(func.coalesce(func.sum(table.c.amount), ZERO)).where(
            table.c.organization_id == organization_id, *conditions))

    as_of = now().date()
    invoice_paid = total(allocations, allocations.c.invoice_ref == invoice["reference"],
                         allocations.c.status.in_(ACTIVE_ALLOCATIONS),
                         allocations.c.recorded_on.between(invoice["recorded_on"], as_of))
    receipt_allocated = total(allocations, allocations.c.payment_ref == receipt["reference"],
                              allocations.c.status.in_(ACTIVE_ALLOCATIONS),
                              allocations.c.recorded_on.between(receipt["recorded_on"], as_of))
    credit = total(credits, credits.c.invoice_ref == invoice["reference"],
                   credits.c.status.in_(("issued", "approved", "posted")),
                   credits.c.recorded_on.between(invoice["recorded_on"], as_of))
    refund = total(refunds, refunds.c.payment_ref == receipt["reference"],
                   refunds.c.status.in_(("paid", "posted", "settled")),
                   refunds.c.recorded_on.between(receipt["recorded_on"], as_of))
    if invoice_paid > invoice["amount"] - credit or receipt_allocated > receipt["amount"] - refund:
        raise HTTPException(422, "Reconcile overapplications, credit notes or refunds before verifying recovery.")
    possible_duplicate = conn.scalar(select(payments.c.reference).join(
        allocations, (allocations.c.organization_id == payments.c.organization_id)
        & (allocations.c.payment_ref == payments.c.reference)).where(
        payments.c.organization_id == organization_id, payments.c.reference != receipt["reference"],
        payments.c.customer_ref == receipt["customer_ref"], payments.c.recorded_on == receipt["recorded_on"],
        payments.c.amount == receipt["amount"], payments.c.status.in_(RECEIVED),
        allocations.c.status.in_(ACTIVE_ALLOCATIONS), allocations.c.invoice_ref == invoice["reference"],
        allocations.c.recorded_on.between(max(receipt["recorded_on"], invoice["recorded_on"]), as_of)).limit(1))
    if possible_duplicate:
        raise HTTPException(422, "Resolve the possible duplicate receipt before verifying recovery.")
    remaining = Decimal(case_review["confirmed_amount"]) - total_recovered(conn, organization_id, finding_id)
    if allocation["amount"] > remaining:
        raise HTTPException(422, "The allocation exceeds the remaining confirmed amount.")
    ident = conn.scalar(insert(recoveries).values(
        organization_id=organization_id, finding_id=finding_id, correction_id=correction_id,
        allocation_ref=allocation_ref, amount=allocation["amount"], settled_on=receipt["recorded_on"], verified_at=now(),
    ).returning(recoveries.c.id))
    audit(conn, organization_id, actor_id, "recovery_verified", {
        "recovery_id": ident, "allocation": allocation_ref, "receipt": receipt["reference"],
        "invoice": invoice["reference"], "amount": str(allocation["amount"]), "reason": reason,
    }, finding_id)
    return {"id": ident, "verified_amount": allocation["amount"], "remaining_amount": remaining - allocation["amount"]}
