"""Phase 3 financial source schema; no detection logic."""
import sqlalchemy as sa
from app.models import Base

metadata = Base.metadata
# Each new relation has an organization-scoped natural key and composite references.
SPECS = {
    "departments": [],
    "roles": [],
    "users": [("role", "roles")],
    "contract_amendments": [("contract", "contract_registry")],
    "billing_schedules": [("contract", "contract_registry")],
    "service_deliveries": [("schedule", "billing_schedules")],
    "invoices": [("contract", "contract_registry")],
    "invoice_lines": [("invoice", "invoices"), ("schedule", "billing_schedules")],
    "payments": [("customer", "customer_registry")],
    "payment_allocations": [("payment", "payments"), ("invoice", "invoices")],
    "discount_approvals": [("contract", "contract_registry")],
    "credit_notes": [("invoice", "invoices")],
    "refunds": [("payment", "payments")],
    "contract_renewals": [("contract", "contract_registry")],
    "data_imports": [],
    "import_validation_errors": [("batch", "data_imports")],
    "audit_events": [],
}
MONEY = {"contract_amendments", "billing_schedules", "service_deliveries", "invoices", "invoice_lines", "payments", "payment_allocations", "discount_approvals", "credit_notes", "refunds", "contract_renewals"}
def registry(name, target):
    return sa.Table(name, metadata,
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
        sa.Column("reference", sa.String(80), primary_key=True),
        sa.Column("source_id", sa.Integer, sa.ForeignKey(target+".id"), nullable=False, unique=True))
registry("customer_registry", "customers")
registry("contract_registry", "contracts")
for name, links in SPECS.items():
    columns = [
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
        sa.Column("reference", sa.String(80), primary_key=True),
        sa.Column("recorded_on", sa.Date, nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("source_file", sa.String(255), nullable=False),
        sa.Column("source_row", sa.Integer, nullable=False),
        sa.Column("source_digest", sa.String(64), nullable=False),
        sa.CheckConstraint("source_row > 0"),
    ]
    if name in MONEY:
        columns += [sa.Column("amount", sa.Numeric(18,2), nullable=False),
                    sa.Column("currency", sa.String(3), nullable=False),
                    sa.CheckConstraint("amount >= 0"),
                    sa.CheckConstraint("currency = 'MYR'")]
    for field, target in links:
        columns += [sa.Column(field+"_ref", sa.String(80), nullable=False),
                    sa.ForeignKeyConstraint(["organization_id", field+"_ref"], [target+".organization_id", target+".reference"])]
    sa.Table(name, metadata, *columns)
