"""Attribute confirmed exposure to billing schedules across detection snapshots."""

import json

import sqlalchemy as sa
from alembic import op

revision = "a71a0f1d0002"
down_revision = "a71a0f1d0001"
branch_labels = None
depends_on = None


def upgrade():
    table = op.create_table(
        "case_exposure_scopes",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("finding_id", sa.String(64), primary_key=True),
        sa.Column("schedule_ref", sa.String(80), primary_key=True),
        sa.ForeignKeyConstraint(["organization_id", "finding_id"],
                                ["case_reviews.organization_id", "case_reviews.finding_id"]),
        sa.ForeignKeyConstraint(["organization_id", "schedule_ref"],
                                ["billing_schedules.organization_id", "billing_schedules.reference"]),
    )
    op.create_index("ix_case_exposure_scopes_org_schedule", "case_exposure_scopes",
                    ["organization_id", "schedule_ref"])
    conn = op.get_bind()
    if conn.dialect.name == "postgresql":
        op.execute("LOCK TABLE case_reviews, detection_findings, detection_observations IN SHARE ROW EXCLUSIVE MODE")
    reviewed = conn.execute(sa.text("""
        SELECT c.organization_id, c.finding_id, c.confirmed_run_id, f.subject_table,
               f.subject_reference, o.evidence
        FROM case_reviews c JOIN detection_findings f
          ON (f.organization_id, f.finding_id) = (c.organization_id, c.finding_id)
        JOIN detection_observations o
          ON (o.organization_id, o.run_id, o.finding_id) =
             (c.organization_id, c.confirmed_run_id, c.finding_id)
        WHERE c.confirmed_amount > 0
    """)).mappings()
    owners = {}
    rows = []
    for row in reviewed:
        evidence = row["evidence"]
        if isinstance(evidence, str):
            evidence = json.loads(evidence)
        schedules = ([row["subject_reference"]] if row["subject_table"] == "billing_schedules" else
                     list(evidence.get("calculation_inputs", {}).get("schedule_attribution", {})))
        if not schedules:
            raise RuntimeError("A confirmed case has no billing schedule evidence.")
        for ref in schedules:
            key = (row["organization_id"], ref)
            previous = owners.setdefault(key, row["confirmed_run_id"])
            if previous != row["confirmed_run_id"]:
                raise RuntimeError("Reconcile overlapping historical confirmations before this migration.")
            rows.append({"organization_id": row["organization_id"], "finding_id": row["finding_id"],
                         "schedule_ref": ref})
    if rows:
        conn.execute(sa.insert(table), rows)


def downgrade():
    op.drop_table("case_exposure_scopes")
