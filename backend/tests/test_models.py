"""Initial schema tests; do not confuse these with financial rule coverage."""

from decimal import Decimal

import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.dialects import postgresql

from app.models import Base, Organization, Customer, Contract


def test_initial_schema_and_monetary_precision():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine, tables=[Organization.__table__, Customer.__table__, Contract.__table__])
    assert set(inspect(engine).get_table_names()) == {"organizations", "customers", "contracts"}
    with Session(engine) as session:
        organization = Organization(name="Fictional MYR Services Sdn Bhd")
        session.add(organization)
        session.flush()
        customer = Customer(organization_id=organization.id, reference="C-001", name="Fictional Customer")
        session.add(customer)
        session.flush()
        session.add(Contract(customer_id=customer.id, reference="CON-001", amount=Decimal("12000.25"), currency="MYR"))
        session.commit()
        amount = session.scalar(select(Contract.amount))
        assert isinstance(amount, Decimal)
        assert amount == Decimal("12000.25")


def test_customer_reference_is_unique_within_organization():
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        first = Organization(name="First fictional organization")
        second = Organization(name="Second fictional organization")
        session.add_all([first, second])
        session.flush()
        session.add_all([
            Customer(organization_id=first.id, reference="C-001", name="First"),
            Customer(organization_id=second.id, reference="C-001", name="Second"),
        ])
        session.commit()
        session.add(Customer(organization_id=first.id, reference="C-001", name="Duplicate"))
        with pytest.raises(IntegrityError):
            session.commit()


def test_financial_column_uses_postgres_numeric():
    amount_column = Contract.__table__.c.amount
    assert amount_column.type.compile(dialect=postgresql.dialect()) == "NUMERIC(18, 2)"
