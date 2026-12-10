"""Store reproducible financial reports."""

import sqlalchemy as sa
from alembic import op

revision = "a81a0f1d0001"
down_revision = "a71a0f1d0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "financial_reports",
        sa.Column("id", sa.String(32), primary_key=True),
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("actor_id", sa.Integer, sa.ForeignKey("web_accounts.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("payload", sa.JSON, nullable=False),
    )
    op.create_index("ix_financial_reports_org_created", "financial_reports", ["organization_id", "created_at", "id"])


def downgrade():
    op.drop_table("financial_reports")
