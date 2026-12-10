# ARCHITECTURE

Approved requirements (not implementation claims).

# 7. TECHNICAL ARCHITECTURE

Use the following architecture unless a documented technical limitation requires an alternative.

## Frontend

- Next.js.
- React.
- TypeScript.
- Custom CSS and Tailwind CSS.
- Radix UI or equivalent accessible headless primitives.
- TanStack Table.
- Apache ECharts.
- Lucide icons.

## Backend

- Python.
- FastAPI.
- SQLAlchemy.
- Pydantic.
- Pandas.
- Python Decimal for monetary calculations.

## Database

- PostgreSQL.
- Alembic database migrations.
- Appropriate relational constraints and indexes.
- PostgreSQL NUMERIC for financial values.

## Testing

- Pytest.
- Backend integration tests.
- Frontend component tests where appropriate.
- Playwright end-to-end testing.

## Infrastructure

- Git.
- GitHub.
- Docker.
- Docker Compose.
- GitHub Actions.
- Environment-based configuration.

## Proposed deployment

- Vercel for the frontend.
- Render or another suitable Python hosting provider for the backend.
- Supabase PostgreSQL or another suitable managed PostgreSQL provider.

Do not require paid services during initial development.

Verify actual hosting limitations before final deployment.

Use a modular monolithic architecture.

Do not introduce unnecessary microservices, message brokers, complex orchestration or infrastructure that does not serve a genuine requirement.

---


# 8. REPOSITORY STRUCTURE

Establish a maintainable repository structure similar to:

```text
invisible-revenue/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/
│   ├── hooks/
│   ├── lib/
│   ├── styles/
│   ├── types/
│   ├── public/
│   └── tests/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── detection/
│   │   ├── reconciliation/
│   │   ├── investigations/
│   │   ├── reporting/
│   │   └── security/
│   ├── migrations/
│   └── tests/
├── data/
│   ├── synthetic/
│   ├── sample-imports/
│   └── ground-truth/
├── scripts/
├── docs/
│   ├── architecture/
│   ├── financial-methodology/
│   ├── design/
│   ├── research/
│   └── testing/
├── .github/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

This structure is a recommended starting point.

Adapt it to the actual repository and framework conventions when necessary.

Document significant changes.

---


# 9. DATABASE ARCHITECTURE

Design a normalized relational database.

Include appropriate entities for:

- Organizations.
- Users.
- Roles.
- Departments.
- Customers.
- Contracts.
- Contract amendments.
- Billing schedules.
- Service deliveries.
- Invoices.
- Invoice line items.
- Payments.
- Payment allocations.
- Discount approvals.
- Credit notes.
- Refunds.
- Contract renewals.
- Data imports.
- Import validation errors.
- Detection rules.
- Detection rule versions.
- Detection runs.
- Findings.
- Finding evidence.
- Investigations.
- Investigation notes.
- Corrective actions.
- Recovery events.
- Audit events.

Define:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Indexes.
- Monetary precision.
- Timestamp handling.
- Record ownership.
- Organization-level isolation.
- Record lifecycle rules.
- Appropriate deletion and retention behavior.

Use database migrations.

Ensure repeated imports and detection scans do not create accidental duplicate records.

Create an entity relationship diagram and a data dictionary.

Do not store financial amounts as floating-point numbers.

---


# 10. SYNTHETIC DATA ENGINEERING

Create a realistic and reproducible synthetic dataset representing at least 12 months of business operations.

Suggested initial scale:

- 400 customers.
- 750 contracts.
- 5,000 service delivery records.
- 4,000 invoices.
- Several thousand invoice line items.
- Several thousand payments.
- Multiple departments.
- Multiple billing arrangements.

Adjust these quantities if necessary for performance and financial consistency.

The dataset must not consist of unrelated randomly generated tables.

Records must form coherent business relationships.

For example:

- Customers have contracts.
- Contracts establish billing obligations.
- Services fulfill contractual obligations.
- Invoices correspond to valid billing events.
- Payments settle invoices.
- Discounts reference approved policies or documented exceptions.
- Credit notes adjust appropriate financial records.

Use a fixed random seed.

Create intentionally injected anomalies alongside normal business records.

Include legitimate exceptions such as:

- Approved discounts.
- Partial billing.
- Milestone billing.
- Contract amendments.
- Legitimate billing delays.
- Valid credit notes.
- Canceled contracts.
- Non-billable services.
- Partial payments.
- Valid payment reallocations.

Create a separate ground-truth manifest identifying injected anomalies.

The production detection engine must never use ground-truth labels during detection.

Ground truth is exclusively for testing and analytical evaluation.

Provide scripts for generating, seeding and resetting the demonstration database.

---


# 37. SECURITY REQUIREMENTS

Implement:

- Secure authentication.
- Server-side authorization.
- Organization-level data isolation where applicable.
- Input validation.
- Safe database queries.
- Secure file upload handling.
- File size limits.
- File type validation.
- Appropriate CORS configuration.
- Secure environment variables.
- Audit logging.
- Database integrity constraints.
- Appropriate error handling.

Do not expose:

- Database credentials.
- API secrets.
- Private configuration.
- Sensitive stack traces.

Do not commit secrets to Git.

Use fictional data in the public demonstration.

Provide isolated resettable demonstration sessions or a safe read-only public demonstration.

Do not allow unrestricted anonymous modifications to shared data.

Do not connect real bank accounts or process real payments.

---

