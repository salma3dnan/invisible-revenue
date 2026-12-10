"""Add tenant directory relationships and timestamped import audit events."""

import sqlalchemy as sa
from alembic import op

revision = "c31a0f1d0007"
down_revision = "c31a0f1d0006"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "department_profiles",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("department_ref", sa.String(80), primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["organization_id", "department_ref"], ["departments.organization_id", "departments.reference"]),
        sa.UniqueConstraint("organization_id", "name", name="uq_department_profiles_owner_name"),
    )

    op.create_table(
        "user_profiles",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("user_ref", sa.String(80), primary_key=True),
        sa.Column("department_ref", sa.String(80)),
        sa.Column("identity_issuer", sa.String(255), nullable=False),
        sa.Column("identity_subject", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["organization_id", "user_ref"], ["users.organization_id", "users.reference"]),
        sa.ForeignKeyConstraint(["organization_id", "department_ref"], ["departments.organization_id", "departments.reference"]),
        sa.UniqueConstraint("organization_id", "identity_issuer", "identity_subject", name="uq_user_profiles_owner_identity"),
    )

    op.create_table(
        "role_permissions",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("role_ref", sa.String(80), primary_key=True),
        sa.Column("permission", sa.String(80), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["organization_id", "role_ref"], ["roles.organization_id", "roles.reference"]),
    )

    op.create_table(
        "contract_departments",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("contract_ref", sa.String(80), primary_key=True),
        sa.Column("department_ref", sa.String(80), nullable=False),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(["organization_id", "contract_ref"], ["contract_registry.organization_id", "contract_registry.reference"]),
        sa.ForeignKeyConstraint(["organization_id", "department_ref"], ["departments.organization_id", "departments.reference"]),
    )

    op.create_table(
        "import_batch_events",
        sa.Column("organization_id", sa.Integer, primary_key=True),
        sa.Column("batch_ref", sa.String(80), primary_key=True),
        sa.Column("source_type", sa.String(80), nullable=False),
        sa.Column("actor_kind", sa.String(20), nullable=False),
        sa.Column("outcome", sa.String(20), nullable=False),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("actor_kind IN ('tenant_credential', 'trusted_operator')"),
        sa.CheckConstraint("outcome IN ('accepted', 'rejected')"),
        sa.ForeignKeyConstraint(["organization_id", "batch_ref"], ["data_imports.organization_id", "data_imports.reference"]),
    )
    op.create_index("ix_contract_departments_owner_department", "contract_departments",
                    ["organization_id", "department_ref"])
    op.create_index("ix_import_batch_events_owner_timestamp", "import_batch_events",
                    ["organization_id", "occurred_at"])


def downgrade():
    op.drop_index("ix_import_batch_events_owner_timestamp", table_name="import_batch_events")
    op.drop_index("ix_contract_departments_owner_department", table_name="contract_departments")
    for table in ("import_batch_events", "contract_departments", "role_permissions",
                  "user_profiles", "department_profiles"):
        op.drop_table(table)
