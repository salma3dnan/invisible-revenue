from sqlalchemy import ForeignKey, ForeignKeyConstraint, String, Numeric, UniqueConstraint, event, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from decimal import Decimal
class Base(DeclarativeBase): pass
class Organization(Base):
    __tablename__='organizations'
    id: Mapped[int]=mapped_column(primary_key=True)
    name: Mapped[str]=mapped_column(String(200))
class Customer(Base):
    __tablename__='customers'
    id: Mapped[int]=mapped_column(primary_key=True)
    organization_id: Mapped[int]=mapped_column(ForeignKey('organizations.id'),index=True)
    reference: Mapped[str]=mapped_column(String(80))
    name: Mapped[str]=mapped_column(String(200))
    __table_args__=(
        UniqueConstraint('organization_id', 'reference'),
        UniqueConstraint('organization_id', 'id', name='uq_customers_organization_id_id'),
    )
class Contract(Base):
    __tablename__='contracts'
    id: Mapped[int]=mapped_column(primary_key=True)
    customer_id: Mapped[int]=mapped_column(ForeignKey('customers.id'),index=True)
    organization_id: Mapped[int]=mapped_column()
    reference: Mapped[str]=mapped_column(String(80))
    amount: Mapped[Decimal]=mapped_column(Numeric(18,2))
    currency: Mapped[str]=mapped_column(String(3),default='MYR')

    __table_args__ = (
        UniqueConstraint("organization_id", "reference", name="uq_contracts_organization_reference"),
        ForeignKeyConstraint(
            ["organization_id", "customer_id"], ["customers.organization_id", "customers.id"],
            name="fk_contracts_organization_customer",
        ),
    )


@event.listens_for(Contract, "before_insert")
def set_contract_organization(mapper, connection, contract):
    """Preserve ORM inserts that identify a contract's owner by customer alone."""
    if contract.organization_id is None:
        contract.organization_id = connection.scalar(
            select(Customer.organization_id).where(Customer.id == contract.customer_id)
        )
