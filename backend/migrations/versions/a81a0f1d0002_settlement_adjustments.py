"""Add an append-only recovery adjustment ledger."""
import sqlalchemy as sa
from alembic import op

revision = "a81a0f1d0002"
down_revision = "a81a0f1d0001"
branch_labels = None
depends_on = None


def upgrade():
    op.create_index("ix_case_recoveries_org_id", "case_recoveries", ["organization_id", "id"], unique=True)
    op.create_table(
        "recovery_adjustments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("organization_id", sa.Integer, nullable=False),
        sa.Column("recovery_id", sa.Integer, nullable=False),
        sa.Column("amount", sa.Numeric(26, 2), nullable=False),
        sa.Column("cumulative_amount", sa.Numeric(26, 2), nullable=False),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("evidence", sa.JSON, nullable=False),
        sa.ForeignKeyConstraint(["organization_id", "recovery_id"],
                                ["case_recoveries.organization_id", "case_recoveries.id"]),
        sa.UniqueConstraint("organization_id", "recovery_id", "cumulative_amount"),
        sa.CheckConstraint("amount > 0 AND cumulative_amount >= amount"),
    )


def downgrade():
    op.drop_table("recovery_adjustments")
    op.drop_index("ix_case_recoveries_org_id", table_name="case_recoveries")
