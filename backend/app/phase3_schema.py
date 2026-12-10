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

# Credential material is issued separately by a trusted operator. The database
# stores only the digest of a high-entropy credential and its explicit scope.
import_credentials = sa.Table(
    "import_credentials", metadata,
    sa.Column("token_digest", sa.String(64), primary_key=True),
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), nullable=False, index=True),
    sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    sa.Column("revoked_at", sa.DateTime(timezone=True)),
)

import_foundation_rows = sa.Table(
    "import_foundation_rows", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("batch_ref", sa.String(80), primary_key=True),
    sa.Column("source_row", sa.Integer, primary_key=True),
    sa.Column("customer_ref", sa.String(80)),
    sa.Column("contract_ref", sa.String(80)),
    sa.CheckConstraint("source_row >= 2", name="ck_foundation_import_source_row"),
    sa.CheckConstraint("(customer_ref IS NULL) <> (contract_ref IS NULL)",
                       name="ck_foundation_import_one_record"),
    sa.ForeignKeyConstraint(["organization_id", "batch_ref"], ["data_imports.organization_id", "data_imports.reference"]),
    sa.ForeignKeyConstraint(["organization_id", "customer_ref"], ["customer_registry.organization_id", "customer_registry.reference"]),
    sa.ForeignKeyConstraint(["organization_id", "contract_ref"], ["contract_registry.organization_id", "contract_registry.reference"]),
)

DETAIL_SOURCES = {
    "billing_terms": ("schedule_ref", "billing_schedules", ("due_on", "grace_until"), False),
    "service_cancellations": ("delivery_ref", "service_deliveries", ("approved_on",), False),
    "invoice_discounts": ("invoice_ref", "invoices", (), True),
    "payment_arrangements": ("invoice_ref", "invoices", ("approved_on", "installment_due_on"), True),
}

for name, (ref, target, dates, has_amount) in DETAIL_SOURCES.items():
    columns = [
        sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
        sa.Column("reference", sa.String(80), primary_key=True),
        sa.Column(ref, sa.String(80), nullable=False),
        sa.Column("recorded_on", sa.Date, nullable=False),
        sa.Column("status", sa.String(32), nullable=False),
        sa.Column("source_file", sa.String(255), nullable=False),
        sa.Column("source_row", sa.Integer, nullable=False),
        sa.Column("source_digest", sa.String(64), nullable=False),
        sa.CheckConstraint("source_row > 0"),
        sa.ForeignKeyConstraint(["organization_id", ref], [f"{target}.organization_id", f"{target}.reference"]),
        sa.Index(f"ix_{name}_owner_link", "organization_id", ref),
    ]
    columns.extend(sa.Column(day, sa.Date, nullable=False) for day in dates)
    if has_amount:
        columns.extend([
            sa.Column("amount", sa.Numeric(18, 2), nullable=False),
            sa.Column("currency", sa.String(3), nullable=False),
            sa.CheckConstraint("amount >= 0"),
            sa.CheckConstraint("currency = 'MYR'"),
        ])
    if name == "billing_terms":
        columns.append(sa.CheckConstraint("grace_until >= due_on"))
    if name == "payment_arrangements":
        columns.append(sa.CheckConstraint("installment_due_on >= approved_on"))
    sa.Table(name, metadata, *columns)

demo_tenants = sa.Table(
    "demo_tenants", metadata,
    sa.Column("organization_id", sa.Integer, sa.ForeignKey("organizations.id"), primary_key=True),
    sa.Column("seed", sa.Integer, nullable=False),
    sa.Column("customers", sa.Integer, nullable=False),
    sa.Column("contracts", sa.Integer, nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.CheckConstraint("customers >= 1 AND contracts >= customers", name="ck_demo_tenants_size"),
)

department_profiles = sa.Table(
    "department_profiles", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("department_ref", sa.String(80), primary_key=True),
    sa.Column("name", sa.String(200), nullable=False),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.ForeignKeyConstraint(["organization_id", "department_ref"], ["departments.organization_id", "departments.reference"]),
    sa.UniqueConstraint("organization_id", "name", name="uq_department_profiles_owner_name"),
)

user_profiles = sa.Table(
    "user_profiles", metadata,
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

role_permissions = sa.Table(
    "role_permissions", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("role_ref", sa.String(80), primary_key=True),
    sa.Column("permission", sa.String(80), primary_key=True),
    sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.ForeignKeyConstraint(["organization_id", "role_ref"], ["roles.organization_id", "roles.reference"]),
)

contract_departments = sa.Table(
    "contract_departments", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("contract_ref", sa.String(80), primary_key=True),
    sa.Column("department_ref", sa.String(80), nullable=False),
    sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.ForeignKeyConstraint(["organization_id", "contract_ref"], ["contract_registry.organization_id", "contract_registry.reference"]),
    sa.ForeignKeyConstraint(["organization_id", "department_ref"], ["departments.organization_id", "departments.reference"]),
    sa.Index("ix_contract_departments_owner_department", "organization_id", "department_ref"),
)

import_batch_events = sa.Table(
    "import_batch_events", metadata,
    sa.Column("organization_id", sa.Integer, primary_key=True),
    sa.Column("batch_ref", sa.String(80), primary_key=True),
    sa.Column("source_type", sa.String(80), nullable=False),
    sa.Column("actor_kind", sa.String(20), nullable=False),
    sa.Column("outcome", sa.String(20), nullable=False),
    sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    sa.CheckConstraint("actor_kind IN ('tenant_credential', 'trusted_operator')"),
    sa.CheckConstraint("outcome IN ('accepted', 'rejected')"),
    sa.ForeignKeyConstraint(["organization_id", "batch_ref"], ["data_imports.organization_id", "data_imports.reference"]),
    sa.Index("ix_import_batch_events_owner_timestamp", "organization_id", "occurred_at"),
)
