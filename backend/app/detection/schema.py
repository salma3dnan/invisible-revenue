"""Phase 4 evidence and observation tables."""

import sqlalchemy as sa

from app.phase3_schema import metadata

detection_runs = sa.Table(
    "detection_runs", metadata,
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
    sa.Column("run_id", sa.String(64), primary_key=True),
    sa.Column("reporting_date", sa.Date, nullable=False),
    sa.Column("rule_version", sa.String(20), nullable=False),
    sa.Column("source_sha256", sa.String(64), nullable=False),
    sa.Column("parameters", sa.JSON, nullable=False),
    sa.Column("summary", sa.JSON, nullable=False),
    sa.Column("status", sa.String(12), nullable=False, server_default="completed"),
    sa.Column("detected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.Index("ix_detection_runs_org_date", "organization_id", "reporting_date"),
)

detection_findings = sa.Table(
    "detection_findings", metadata,
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
    sa.Column("finding_id", sa.String(64), primary_key=True),
    sa.Column("rule_code", sa.String(40), nullable=False),
    sa.Column("subject_table", sa.String(80), nullable=False),
    sa.Column("subject_reference", sa.String(80), nullable=False),
    sa.Column("investigation_status", sa.String(20), nullable=False, server_default="open"),
    sa.Column("first_detected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.CheckConstraint("investigation_status IN ('open', 'in_review', 'dismissed', 'confirmed', 'closed')"),
    sa.UniqueConstraint("organization_id", "rule_code", "subject_table", "subject_reference",
                        name="uq_detection_findings_subject"),
)

detection_observations = sa.Table(
    "detection_observations", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("run_id", sa.String(64), primary_key=True),
    sa.Column("finding_id", sa.String(64), primary_key=True),
    sa.Column("classification", sa.String(50), nullable=False),
    sa.Column("currency", sa.String(3), nullable=False),
    sa.Column("expected_amount", sa.Numeric(26, 2), nullable=False),
    sa.Column("actual_amount", sa.Numeric(26, 2), nullable=False),
    sa.Column("discrepancy", sa.Numeric(26, 2), nullable=False),
    sa.Column("suspected_exposure", sa.Numeric(26, 2), nullable=False),
    sa.Column("priority", sa.String(10), nullable=False),
    sa.Column("evidence", sa.JSON, nullable=False),
    sa.CheckConstraint("currency = 'MYR'"),
    sa.CheckConstraint("discrepancy > 0 AND suspected_exposure >= 0 AND suspected_exposure <= discrepancy"),
    sa.CheckConstraint("classification = 'suspected_revenue_exposure' OR suspected_exposure = 0"),
    sa.CheckConstraint("priority IN ('critical', 'high', 'medium', 'low')"),
    sa.ForeignKeyConstraint(["organization_id", "run_id"],
                            ["detection_runs.organization_id", "detection_runs.run_id"]),
    sa.ForeignKeyConstraint(["organization_id", "finding_id"],
                            ["detection_findings.organization_id", "detection_findings.finding_id"]),
    sa.Index("ix_detection_observations_org_finding", "organization_id", "finding_id"),
)
