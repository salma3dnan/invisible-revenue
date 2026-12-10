"""Persist immutable report projections under the organization boundary."""
import sqlalchemy as sa

from app.workspace.schema import metadata

reports = sa.Table(
    "financial_reports", metadata,
    sa.Column("id", sa.String(32), primary_key=True),
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False),
    sa.Column("actor_id", sa.Integer, sa.ForeignKey("web_accounts.id"), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("payload", sa.JSON, nullable=False),
    sa.Index("ix_financial_reports_org_created", "organization_id", "created_at", "id"),
)

adjustments = sa.Table(
    "recovery_adjustments", metadata,
    sa.Column("id", sa.Integer, primary_key=True),
    sa.Column("organization_id", sa.Integer, nullable=False),
    sa.Column("recovery_id", sa.Integer, nullable=False),
    sa.Column("amount", sa.Numeric(26, 2), nullable=False),
    sa.Column("cumulative_amount", sa.Numeric(26, 2), nullable=False),
    sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("evidence", sa.JSON, nullable=False),
    sa.ForeignKeyConstraint(["organization_id", "recovery_id"], ["case_recoveries.organization_id", "case_recoveries.id"]),
    sa.UniqueConstraint("organization_id", "recovery_id", "cumulative_amount"),
    sa.CheckConstraint("amount > 0 AND cumulative_amount >= amount"),
)

recoveries = metadata.tables["case_recoveries"]
sa.Index("ix_case_recoveries_org_id", recoveries.c.organization_id, recoveries.c.id, unique=True)
