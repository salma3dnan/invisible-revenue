"""Backfill contract organization ownership and scope contract references."""

import sqlalchemy as sa
from alembic import op

revision = "c31a0f1d0003"
down_revision = "c31a0f1d0002"
branch_labels = None
depends_on = None

NAMING = {"uq": "%(table_name)s_%(column_0_name)s_key"}


def upgrade():
    postgres = op.get_bind().dialect.name == "postgresql"
    if postgres:
        op.execute("LOCK TABLE customers, contracts IN SHARE ROW EXCLUSIVE MODE")
    with op.batch_alter_table("customers", naming_convention=NAMING) as batch:
        batch.create_unique_constraint("uq_customers_organization_id_id", ["organization_id", "id"])
    op.add_column("contracts", sa.Column("organization_id", sa.Integer(), nullable=True))
    op.execute("""
        UPDATE contracts
        SET organization_id = (SELECT organization_id FROM customers WHERE id = contracts.customer_id)
    """)
    with op.batch_alter_table("contracts", naming_convention=NAMING) as batch:
        batch.drop_constraint("contracts_reference_key", type_="unique")
        batch.create_unique_constraint("uq_contracts_organization_reference", ["organization_id", "reference"])
        batch.create_foreign_key(
            "fk_contracts_organization_customer", "customers",
            ["organization_id", "customer_id"], ["organization_id", "id"],
        )
        batch.alter_column("organization_id", existing_type=sa.Integer(), nullable=False)
    if postgres:
        op.execute("""
            CREATE FUNCTION default_contract_organization() RETURNS trigger
            LANGUAGE plpgsql AS $$
            BEGIN
                IF NEW.organization_id IS NULL THEN
                    SELECT organization_id INTO NEW.organization_id FROM customers
                    WHERE id = NEW.customer_id;
                END IF;
                RETURN NEW;
            END;
            $$;
        """)
        op.execute("""
            CREATE TRIGGER contracts_default_organization
            BEFORE INSERT ON contracts FOR EACH ROW
            EXECUTE FUNCTION default_contract_organization()
        """)


def downgrade():
    if op.get_bind().dialect.name == "postgresql":
        op.execute("LOCK TABLE customers, contracts IN SHARE ROW EXCLUSIVE MODE")
    duplicate = op.get_bind().execute(sa.text("""
        SELECT 1 FROM contracts GROUP BY reference HAVING count(*) > 1 LIMIT 1
    """)).scalar()
    if duplicate:
        raise RuntimeError("Resolve duplicate contract references across organizations before downgrading")

    if op.get_bind().dialect.name == "postgresql":
        op.execute("DROP TRIGGER contracts_default_organization ON contracts")
        op.execute("DROP FUNCTION default_contract_organization()")
    with op.batch_alter_table("contracts", naming_convention=NAMING) as batch:
        batch.drop_constraint("fk_contracts_organization_customer", type_="foreignkey")
        batch.drop_constraint("uq_contracts_organization_reference", type_="unique")
        batch.create_unique_constraint("contracts_reference_key", ["reference"])
        batch.drop_column("organization_id")
    with op.batch_alter_table("customers", naming_convention=NAMING) as batch:
        batch.drop_constraint("uq_customers_organization_id_id", type_="unique")
