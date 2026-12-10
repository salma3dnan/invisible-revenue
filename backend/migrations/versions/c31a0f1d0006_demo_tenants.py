"""Identify disposable synthetic fixture tenants and their configuration."""

import sqlalchemy as sa
from alembic import op

revision = "c31a0f1d0006"
down_revision = "c31a0f1d0005"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "demo_tenants",
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
        sa.Column("seed", sa.Integer, nullable=False),
        sa.Column("customers", sa.Integer, nullable=False),
        sa.Column("contracts", sa.Integer, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("customers >= 1 AND contracts >= customers", name="ck_demo_tenants_size"),
    )


def downgrade():
    op.drop_table("demo_tenants")
