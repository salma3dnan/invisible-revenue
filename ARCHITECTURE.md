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




## Implemented technical foundation supplement — 2026-12-10
The product remains a modular monolith in foundation stage. Existing migration `b02151f4a9df` creates `organizations`, `customers` and `contracts` only. The remaining authorized schema entities are still planned, not implemented. Contract references are currently globally unique, and contracts have no direct organization ownership field; a careful backwards-compatible migration with server-side tenant controls is required before exposing contract data APIs.

**API contracts:** `GET /health` returns HTTP 200 `{"status":"ok","service":"invisible-revenue"}` as database-independent liveness. `GET /health/ready` executes `SELECT 1` against the explicitly configured `DATABASE_URL`, returning HTTP 200 `{"status":"ready","service":"invisible-revenue"}` or HTTP 503 `{"detail":"Database not ready"}`. Errors must never expose credentials. These endpoints are health checks, not user/business data access.

`app.config` rejects missing database configuration; `app.db` provides a lazy SQLAlchemy engine with pre-ping and a session generator for future authenticated endpoints. Compose declares PostgreSQL 16, waits for DB health, runs Alembic when starting the API and publishes only localhost API/frontend ports; Docker is development-only. GitHub Actions is configured for real PostgreSQL migration plus pytest, and Next.js build/TypeScript check. Workflow configuration does not establish successful execution.

Frontend has typed Next.js App Router, metadata and editorial placeholder with original approved palette; no fabricated financial data. Financial engine, auth, organization isolation, full import schema, licensed photographs and browser verification remain deferred. Local env example contains disposable demonstration credentials and must not be reused in production.

## Phase 3 offline import access and provenance

The application still exposes only health and readiness over HTTP.
Trusted offline operators can issue a random, expiring import
credential for exactly one organization. PostgreSQL stores its SHA-256
digest and revocation timestamp. The tenant-scoped import and history
functions verify the credential and organization in the same
transaction as the operation. Restricted callers must use those
functions through a trusted application process. The direct importer
and token issuance are privileged operator functions. The credential
grants offline import and history access, without enabling end-user
login or changing deployment permissions.

Accepted financial rows retain a source file, row number and checksum.
New customer and contract rows link to their accepted batch through
`import_foundation_rows`. Existing source rows are preserved.
Historical foundation imports lack sufficient persisted row detail
to backfill exact lineage. The accepted batch and its financial
writes are atomic. A rejected file uses a savepoint to roll back
financial writes before persisting its sanitized failure evidence.

## Managed synthetic tenants

From `backend`, run the migrations against a disposable PostgreSQL
database and use the following operator commands. The first command
returns the organization ID for the subsequent commands.

```sh
python -m alembic upgrade head
python -m app.phase3_seed create --customers 4 --contracts 8
python -m app.phase3_seed seed ORGANIZATION_ID
python -m app.phase3_seed reset ORGANIZATION_ID
python -m app.phase3_seed seed ORGANIZATION_ID
```

The demo registry stores the seed and dimensions. Each source file
commits independently, so retrying the same demo resumes safely after
an interruption. Reset is transactional and requires a registered
synthetic tenant. It clears that tenant's data and retains its identity
and fixture configuration so it can be seeded again.
