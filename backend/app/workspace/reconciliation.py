"""Review changes to source funding without rewriting verified settlements."""
import sqlalchemy as sa

from app.identity import now
from app.workspace.access import ZERO, audit
from app.workspace.reporting_schema import adjustments
from app.workspace.schema import metadata, recoveries

POSTED_REFUNDS = ("paid", "posted", "settled")
ACTIVE = ("allocated", "posted", "applied")
VOID = ("void", "voided", "reversed", "cancelled")
BATCH_LIMIT = 100


def amount_adjusted(org, recovery_id, cutoff=None):
    query = sa.select(sa.func.coalesce(sa.func.sum(adjustments.c.amount), ZERO)).where(
        adjustments.c.organization_id == org, adjustments.c.recovery_id == recovery_id)
    if cutoff is not None:
        query = query.where(adjustments.c.recorded_at <= cutoff)
    return query.scalar_subquery()


def net_amount(org, cutoff=None):
    return (recoveries.c.amount - amount_adjusted(org, recoveries.c.id, cutoff)).label("net_amount")


def recorded_source(row):
    return {"reference": row["reference"], "file": row["source_file"],
            "row": row["source_row"], "sha256": row["source_digest"]}


def review_one(conn, org, recovery, today):
    allocation_table, payment_table, refund_table, credit_table, invoices = (
        metadata.tables[name] for name in ("payment_allocations", "payments", "refunds", "credit_notes", "invoices"))
    reference = recovery["allocation_ref"]
    allocation = conn.execute(sa.select(allocation_table).where(
        allocation_table.c.organization_id == org, allocation_table.c.reference == reference)).mappings().one()
    receipt = conn.execute(sa.select(payment_table).where(payment_table.c.organization_id == org,
        payment_table.c.reference == allocation["payment_ref"])).mappings().one()
    refund_rows = conn.execute(sa.select(refund_table).where(
        refund_table.c.organization_id == org, refund_table.c.payment_ref == receipt["reference"],
        refund_table.c.recorded_on <= today).order_by(refund_table.c.reference).limit(201)).mappings().all()
    amount = recovery["amount"]
    prior = recovery["deducted"]
    evidence = {"allocation": recorded_source(allocation), "payment": recorded_source(receipt)}
    base = {"id": recovery["id"], "finding_id": recovery["finding_id"], "allocation_ref": reference,
            "deducted": prior, "pending_amount": ZERO}
    if allocation["status"] in VOID:
        target = amount
        evidence["reason"] = "allocation_reversed"
    elif len(refund_rows) > 200:
        return {**base, "status": "unresolved", "reason": "too_many_refunds"}
    else:
        posted = [row for row in refund_rows if row["status"] in POSTED_REFUNDS
                  and row["recorded_on"] >= receipt["recorded_on"]]
        refunded = sum((row["amount"] for row in posted), ZERO)
        capacity = max(receipt["amount"] - refunded, ZERO)
        applied = conn.scalar(sa.select(sa.func.coalesce(sa.func.sum(allocation_table.c.amount), ZERO))
            .where(allocation_table.c.organization_id == org,
                   allocation_table.c.payment_ref == receipt["reference"],
                   allocation_table.c.status.in_(ACTIVE), allocation_table.c.recorded_on <= today))
        credits = conn.scalar(sa.select(credit_table.c.reference).where(credit_table.c.organization_id == org,
            credit_table.c.invoice_ref == allocation["invoice_ref"], credit_table.c.status.in_(("issued", "approved", "posted")),
            credit_table.c.recorded_on > recovery["settled_on"], credit_table.c.recorded_on <= today).limit(1))
        if allocation["status"] not in ACTIVE or receipt["status"] not in {"received", "posted", "cleared", "installment_received"}:
            return {**base, "status": "unresolved", "reason": "ineligible_source_status"}
        if refunded and applied > capacity and applied != allocation["amount"]:
            return {**base, "status": "unresolved", "reason": "shared_receipt_refund"}
        if refund_rows and any(row["status"] not in POSTED_REFUNDS or row["recorded_on"] < receipt["recorded_on"] for row in refund_rows):
            base["warning"] = "refund_status_or_date_unverified"
        invoice_status = conn.scalar(sa.select(invoices.c.status).where(
            invoices.c.organization_id == org, invoices.c.reference == allocation["invoice_ref"]))
        if invoice_status in VOID:
            base["warning"] = "void_invoice_requires_settlement_review"
        if credits:
            base["warning"] = "credit_note_requires_settlement_review"
        target = max(amount - capacity, ZERO) if refunded else ZERO
        evidence["reason"] = "posted_refund"
        evidence["refunds"] = [recorded_source(row) for row in posted]
    if target < prior:
        return {**base, "status": "unresolved", "reason": "previous_adjustment_requires_review"}
    if target == prior:
        return {**base, "status": "unresolved" if "warning" in base else "reconciled"}
    return {**base, "status": "pending", "pending_amount": target - prior, "evidence": evidence}


def review_batch(conn, org, *, after, actor=None):
    rows = conn.execute(sa.select(recoveries, amount_adjusted(org, recoveries.c.id).label("deducted"))
        .where(recoveries.c.organization_id == org, recoveries.c.id > after)
        .order_by(recoveries.c.id).limit(BATCH_LIMIT + 1)).mappings().all()
    timestamp = now()
    results = []
    for source in rows[:BATCH_LIMIT]:
        row = review_one(conn, org, source, timestamp.date())
        amount = row["pending_amount"]
        if actor is not None and amount > ZERO:
            cumulative = row["deducted"] + amount
            conn.execute(sa.insert(adjustments).values(organization_id=org, recovery_id=row["id"],
                amount=amount, cumulative_amount=cumulative, recorded_at=timestamp, evidence=row["evidence"]))
            audit(conn, org, actor, "recovery_adjusted", {
                "recovery_id": row["id"], "amount": format(amount, ".2f"), **row["evidence"]
            }, row["finding_id"])
            row = {**row, "status": "adjusted", "deducted": cumulative}
        results.append(row)
    return {"items": results, "next_after": rows[BATCH_LIMIT - 1]["id"] if len(rows) > BATCH_LIMIT else None}
