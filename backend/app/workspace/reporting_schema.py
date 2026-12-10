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
