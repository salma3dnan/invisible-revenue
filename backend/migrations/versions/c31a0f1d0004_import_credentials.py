"""Add scoped import credentials and persisted foundation source lineage."""

import sqlalchemy as sa
from alembic import op

revision = "c31a0f1d0004"
down_revision = "c31a0f1d0003"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "import_credentials",
        sa.Column("token_digest", sa.String(64), primary_key=True),
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_import_credentials_organization_id", "import_credentials", ["organization_id"])
    op.create_table(
        "import_foundation_rows",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("batch_ref", sa.String(80), primary_key=True),
        sa.Column("source_row", sa.Integer, primary_key=True),
        sa.Column("customer_ref", sa.String(80)),
        sa.Column("contract_ref", sa.String(80)),
        sa.CheckConstraint("source_row >= 2", name="ck_foundation_import_source_row"),
        sa.CheckConstraint("(customer_ref IS NULL) <> (contract_ref IS NULL)",
                           name="ck_foundation_import_one_record"),
        sa.ForeignKeyConstraint(
            ["organization_id", "batch_ref"], ["data_imports.organization_id", "data_imports.reference"],
        ),
        sa.ForeignKeyConstraint(
            ["organization_id", "customer_ref"], ["customer_registry.organization_id", "customer_registry.reference"],
        ),
        sa.ForeignKeyConstraint(
            ["organization_id", "contract_ref"], ["contract_registry.organization_id", "contract_registry.reference"],
        ),
    )


def downgrade():
    op.drop_table("import_foundation_rows")
    op.drop_index("ix_import_credentials_organization_id", table_name="import_credentials")
    op.drop_table("import_credentials")
