"""Enforce tenant ownership on PostgreSQL foundation registries."""

from alembic import op

revision = "c31a0f1d0002"
down_revision = "c31a0f1d0001"
branch_labels = None
depends_on = None


def upgrade():
    if op.get_bind().dialect.name != "postgresql":
        return

    # Block concurrent changes between validating old rows and installing guards.
    op.execute("LOCK TABLE customers, contracts, customer_registry, contract_registry IN SHARE ROW EXCLUSIVE MODE")
    op.execute("""
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1 FROM customer_registry r JOIN customers c ON c.id = r.source_id
                WHERE r.organization_id <> c.organization_id
            ) OR EXISTS (
                SELECT 1 FROM contract_registry r JOIN contracts k ON k.id = r.source_id
                JOIN customers c ON c.id = k.customer_id
                WHERE r.organization_id <> c.organization_id
            ) THEN
                RAISE EXCEPTION 'Resolve existing registry ownership mismatches before upgrading'
                    USING ERRCODE = '23514';
            END IF;
        END;
        $$;
    """)
    op.execute("""
        CREATE FUNCTION enforce_registry_ownership() RETURNS trigger
        LANGUAGE plpgsql AS $$
        DECLARE owner_id integer;
        BEGIN
            IF TG_TABLE_NAME = 'customer_registry' THEN
                SELECT organization_id INTO owner_id FROM customers
                WHERE id = NEW.source_id FOR SHARE;
            ELSE
                SELECT c.organization_id INTO owner_id FROM contracts k
                JOIN customers c ON c.id = k.customer_id
                WHERE k.id = NEW.source_id FOR SHARE OF k, c;
            END IF;
            IF owner_id IS DISTINCT FROM NEW.organization_id THEN
                RAISE EXCEPTION 'Registry organization must match source organization'
                    USING ERRCODE = '23514';
            END IF;
            RETURN NEW;
        END;
        $$;
    """)
    op.execute("""
        CREATE FUNCTION preserve_registered_ownership() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_TABLE_NAME = 'customers' THEN
                IF NEW.organization_id <> OLD.organization_id AND (
                    EXISTS (SELECT 1 FROM customer_registry WHERE source_id = OLD.id)
                    OR EXISTS (
                        SELECT 1 FROM contracts k JOIN contract_registry r ON r.source_id = k.id
                        WHERE k.customer_id = OLD.id
                    )
                ) THEN
                    RAISE EXCEPTION 'Cannot transfer a registered customer'
                        USING ERRCODE = '23514';
                END IF;
            ELSE
                PERFORM 1 FROM customers WHERE id = NEW.customer_id FOR SHARE;
                IF EXISTS (
                    SELECT 1 FROM contract_registry r JOIN customers c ON c.id = NEW.customer_id
                    WHERE r.source_id = OLD.id AND r.organization_id <> c.organization_id
                ) THEN
                    RAISE EXCEPTION 'Cannot transfer a registered contract across organizations'
                        USING ERRCODE = '23514';
                END IF;
            END IF;
            RETURN NEW;
        END;
        $$;
    """)
    for table in ("customer_registry", "contract_registry"):
        op.execute(f"""
            CREATE TRIGGER {table}_ownership
            BEFORE INSERT OR UPDATE OF source_id, organization_id ON {table}
            FOR EACH ROW EXECUTE FUNCTION enforce_registry_ownership()
        """)
    for table, column in (("customers", "organization_id"), ("contracts", "customer_id")):
        op.execute(f"""
            CREATE TRIGGER {table}_ownership
            BEFORE UPDATE OF {column} ON {table}
            FOR EACH ROW EXECUTE FUNCTION preserve_registered_ownership()
        """)


def downgrade():
    if op.get_bind().dialect.name != "postgresql":
        return
    for table in ("customers", "contracts", "customer_registry", "contract_registry"):
        op.execute(f"DROP TRIGGER {table}_ownership ON {table}")
    op.execute("DROP FUNCTION preserve_registered_ownership()")
    op.execute("DROP FUNCTION enforce_registry_ownership()")
