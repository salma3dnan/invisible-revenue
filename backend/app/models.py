from sqlalchemy import ForeignKey, String, Numeric, UniqueConstraint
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
    __table_args__=(UniqueConstraint('organization_id','reference'),)
class Contract(Base):
    __tablename__='contracts'
    id: Mapped[int]=mapped_column(primary_key=True)
    customer_id: Mapped[int]=mapped_column(ForeignKey('customers.id'),index=True)
    reference: Mapped[str]=mapped_column(String(80),unique=True)
    amount: Mapped[Decimal]=mapped_column(Numeric(18,2))
    currency: Mapped[str]=mapped_column(String(3),default='MYR')
