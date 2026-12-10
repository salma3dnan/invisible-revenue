"""Add normalized billing terms and financial exception source documents."""

import sqlalchemy as sa
from alembic import op

revision = "c31a0f1d0005"
down_revision = "c31a0f1d0004"
branch_labels = None
depends_on = None

SOURCES = {
    "billing_terms": ("schedule_ref", "billing_schedules", ("due_on", "grace_until"), False),
    "service_cancellations": ("delivery_ref", "service_deliveries", ("approved_on",), False),
    "invoice_discounts": ("invoice_ref", "invoices", (), True),
    "payment_arrangements": ("invoice_ref", "invoices", ("approved_on", "installment_due_on"), True),
}


def upgrade():
    for name, (ref, target, dates, has_amount) in SOURCES.items():
        columns = [
            sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
            sa.Column("reference", sa.String(80), primary_key=True),
            sa.Column(ref, sa.String(80), nullable=False),
            sa.Column("recorded_on", sa.Date, nullable=False),
            sa.Column("status", sa.String(32), nullable=False),
            sa.Column("source_file", sa.String(255), nullable=False),
            sa.Column("source_row", sa.Integer, nullable=False),
            sa.Column("source_digest", sa.String(64), nullable=False),
            sa.CheckConstraint("source_row > 0"),
            sa.ForeignKeyConstraint(["organization_id", ref], [f"{target}.organization_id", f"{target}.reference"]),
        ]
        columns.extend(sa.Column(day, sa.Date, nullable=False) for day in dates)
        if has_amount:
            columns.extend([
                sa.Column("amount", sa.Numeric(18, 2), nullable=False),
                sa.Column("currency", sa.String(3), nullable=False),
                sa.CheckConstraint("amount >= 0"),
                sa.CheckConstraint("currency = 'MYR'"),
            ])
        if name == "billing_terms":
            columns.append(sa.CheckConstraint("grace_until >= due_on"))
        if name == "payment_arrangements":
            columns.append(sa.CheckConstraint("installment_due_on >= approved_on"))
        op.create_table(name, *columns)
        op.create_index(f"ix_{name}_owner_link", name, ["organization_id", ref])


def downgrade():
    for name, (ref, _, _, _) in reversed(SOURCES.items()):
        op.drop_index(f"ix_{name}_owner_link", table_name=name)
        op.drop_table(name)
