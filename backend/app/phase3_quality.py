"""Tenant-scoped data quality controls over imported financial records."""

from sqlalchemy import func, select

from app.phase3_access import require_import_access
from app.phase3_schema import metadata


def _balance_control(conn, organization_id, parent, child, child_reference):
    child_totals = (
        select(child_reference.label("reference"), func.sum(child.c.amount).label("amount"))
        .where(child.c.organization_id == organization_id)
        .group_by(child_reference)
        .subquery()
    )
    difference = parent.c.amount - func.coalesce(child_totals.c.amount, 0)
    statement = (
        select(
            func.count().label("parent_count"),
            func.count().filter(child_totals.c.reference.is_(None)).label("missing_children"),
            func.count().filter(difference != 0).label("nonzero_balances"),
            func.coalesce(func.sum(parent.c.amount), 0).label("parent_total"),
            func.coalesce(func.sum(child_totals.c.amount), 0).label("child_total"),
            func.coalesce(func.sum(difference), 0).label("balance"),
        )
        .select_from(parent.outerjoin(child_totals, child_totals.c.reference == parent.c.reference))
        .where(parent.c.organization_id == organization_id)
    )
    return dict(conn.execute(statement).mappings().one())


def report_tenant_quality(engine, organization_id, token):
    """Summarize import and accounting controls without classifying revenue exposure."""
    batches = metadata.tables["data_imports"]
    lines = metadata.tables["invoice_lines"]
    allocations = metadata.tables["payment_allocations"]
    with engine.begin() as conn:
        # Lock in the same order as import so controls cover a stable tenant view.
        organizations = metadata.tables["organizations"]
        conn.scalar(select(organizations.c.id).where(
            organizations.c.id == organization_id
        ).with_for_update(read=True))
        require_import_access(conn, organization_id, token)
        outcomes = conn.execute(
            select(batches.c.status, func.count())
            .where(batches.c.organization_id == organization_id)
            .group_by(batches.c.status)
        )
        batch_counts = {status: count for status, count in outcomes}
        return {
            "accepted_imports": batch_counts.get("accepted", 0),
            "rejected_imports": batch_counts.get("rejected", 0),
            "invoice_lines": _balance_control(
                conn, organization_id, metadata.tables["invoices"], lines, lines.c.invoice_ref,
            ),
            "payment_allocations": _balance_control(
                conn, organization_id, metadata.tables["payments"], allocations, allocations.c.payment_ref,
            ),
        }
