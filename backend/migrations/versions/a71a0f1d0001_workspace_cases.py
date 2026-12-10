"""Case review, corrective invoices, recovery evidence and workspace audit."""

import sqlalchemy as sa
from alembic import op

revision = "a71a0f1d0001"
down_revision = "f61a0f1d0001"
branch_labels = None
depends_on = None


def finding_fk():
    return sa.ForeignKeyConstraint(
        ["organization_id", "finding_id"],
        ["detection_findings.organization_id", "detection_findings.finding_id"],
    )


def upgrade():
    op.create_table(
        "case_reviews",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("finding_id", sa.String(64), primary_key=True),
        sa.Column("assignee_id", sa.Integer),
        sa.Column("due_on", sa.Date),
        sa.Column("confirmed_amount", sa.Numeric(26, 2)),
        sa.Column("confirmed_at", sa.DateTime(timezone=True)),
        sa.Column("confirmed_run_id", sa.String(64)),
        finding_fk(),
        sa.ForeignKeyConstraint(["assignee_id", "organization_id"],
                                ["web_memberships.account_id", "web_memberships.organization_id"]),
        sa.ForeignKeyConstraint(["organization_id", "confirmed_run_id", "finding_id"],
                                ["detection_observations.organization_id", "detection_observations.run_id",
                                 "detection_observations.finding_id"]),
        sa.CheckConstraint("confirmed_amount >= 0"),
    )

    op.create_table(
        "workspace_events",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("finding_id", sa.String(64)),
        sa.Column("actor_id", sa.Integer, sa.ForeignKey("web_accounts.id"), nullable=False),
        sa.Column("action", sa.String(40), nullable=False),
        sa.Column("detail", sa.JSON, nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        finding_fk(),
    )

    op.create_table(
        "case_corrections",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("organization_id", sa.Integer, nullable=False),
        sa.Column("finding_id", sa.String(64), nullable=False),
        sa.Column("invoice_ref", sa.String(80)),
        sa.Column("description", sa.String(2000), nullable=False),
        finding_fk(),
        sa.ForeignKeyConstraint(["organization_id", "invoice_ref"], ["invoices.organization_id", "invoices.reference"]),
        sa.UniqueConstraint("organization_id", "invoice_ref", name="uq_case_corrections_invoice"),
        sa.UniqueConstraint("organization_id", "finding_id", "id", name="uq_case_corrections_identity"),
    )

    op.create_table(
        "case_recoveries",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("organization_id", sa.Integer, nullable=False),
        sa.Column("finding_id", sa.String(64), nullable=False),
        sa.Column("correction_id", sa.Integer, nullable=False),
        sa.Column("allocation_ref", sa.String(80), nullable=False),
        sa.Column("amount", sa.Numeric(26, 2), nullable=False),
        sa.Column("settled_on", sa.Date, nullable=False),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        finding_fk(),
        sa.ForeignKeyConstraint(["organization_id", "finding_id", "correction_id"],
                                ["case_corrections.organization_id", "case_corrections.finding_id", "case_corrections.id"]),
        sa.ForeignKeyConstraint(["organization_id", "allocation_ref"],
                                ["payment_allocations.organization_id", "payment_allocations.reference"]),
        sa.UniqueConstraint("organization_id", "allocation_ref", name="uq_case_recoveries_allocation"),
        sa.CheckConstraint("amount > 0"),
    )
    op.create_index("ix_workspace_events_org_case_id", "workspace_events", ["organization_id", "finding_id", "id"])
    op.create_index("ix_workspace_events_org_id", "workspace_events", ["organization_id", "id"])
    op.create_index("ix_case_recoveries_org_case", "case_recoveries", ["organization_id", "finding_id"])
    op.create_index("ix_detection_runs_org_detected", "detection_runs", ["organization_id", "detected_at", "run_id"])


def downgrade():
    op.drop_index("ix_detection_runs_org_detected", table_name="detection_runs")
    for table in ("case_recoveries", "case_corrections", "workspace_events", "case_reviews"):
        op.drop_table(table)
