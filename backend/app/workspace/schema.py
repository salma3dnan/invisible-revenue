"""Interactive case, corrective invoice and settlement records."""
import sqlalchemy as sa

from app.detection.schema import detection_runs, metadata
from app import identity_schema


sa.Index("ix_detection_runs_org_detected", detection_runs.c.organization_id,
         detection_runs.c.detected_at, detection_runs.c.run_id)


def finding_fk():
    return sa.ForeignKeyConstraint(
        ["organization_id", "finding_id"],
        ["detection_findings.organization_id", "detection_findings.finding_id"],
    )


review = sa.Table(
    "case_reviews", metadata,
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

events = sa.Table(
    "workspace_events", metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False),
    sa.Column("finding_id", sa.String(64)),
    sa.Column("actor_id", sa.Integer, sa.ForeignKey("web_accounts.id"), nullable=False),
    sa.Column("action", sa.String(40), nullable=False),
    sa.Column("detail", sa.JSON, nullable=False),
    sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    finding_fk(),
    sa.Index("ix_workspace_events_org_case_id", "organization_id", "finding_id", "id"),
    sa.Index("ix_workspace_events_org_id", "organization_id", "id"),
)

corrections = sa.Table(
    "case_corrections", metadata,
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

recoveries = sa.Table(
    "case_recoveries", metadata,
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
    sa.Index("ix_case_recoveries_org_case", "organization_id", "finding_id"),
)

exposure_scopes = sa.Table(
    "case_exposure_scopes", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("finding_id", sa.String(64), primary_key=True),
    sa.Column("schedule_ref", sa.String(80), primary_key=True),
    sa.ForeignKeyConstraint(["organization_id", "finding_id"],
                            ["case_reviews.organization_id", "case_reviews.finding_id"]),
    sa.ForeignKeyConstraint(["organization_id", "schedule_ref"],
                            ["billing_schedules.organization_id", "billing_schedules.reference"]),
    sa.Index("ix_case_exposure_scopes_org_schedule", "organization_id", "schedule_ref"),
)
