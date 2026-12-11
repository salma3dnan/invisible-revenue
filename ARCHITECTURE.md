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

## Original deployment proposal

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

## Phase 3 financial data dictionary

| Relations | Key and relationship | Semantics |
| --- | --- | --- |
| Organizations, customers, contracts | Customers belong to one organization. Contracts use a composite customer foreign key and tenant-local reference. | Amounts use MYR and financial values use NUMERIC(18,2). Foundation customer and contract registry tables connect the imported reference to its database ID. |
| Departments, profiles, users, roles, permissions | Directory references use organization and reference as a composite key. Contract department assignments and user profiles reference the same tenant. | Identity profiles record issuer and subject. Role permissions form a tenant-local catalog. |
| Amendments, renewals, billing schedules, billing terms | Amendments and renewal records refer to the contract. Billing terms refer to a billing schedule. | Scheduled obligations and adjustment amounts are dated. Terms include due date and the end of the grace period. |
| Deliveries and cancellations | Deliveries reference schedules. A cancellation references its delivery. | Completion and approved cancellation evidence are recorded separately. |
| Invoices, lines, discounts, discount approvals, credit notes | Lines reference both invoice and schedule. Discounts and credits reference invoices. Approval records reference the relevant contract. | Net invoice line values, applied discounts and authorization evidence remain separately visible. |
| Payments, allocations, refunds, arrangements | Allocations link payments to invoices. Refunds reference original payments. Arrangements reference invoices. | Payments represent receipts and allocations represent applications. The difference can be an unallocated balance. |
| Import batches, validation errors, lineage, events | Batches have unique source identities within organizations. Errors, foundation lineage and audit events have scoped foreign keys into batches. | Source checksum and row identify evidence. New audit events include source type, actor kind, outcome and a timezone-aware timestamp. |
| Import credentials | A credential is issued to a single organization with an expiration and optional revocation timestamp. | Offline import, import history and quality reports verify credentials. HTTP has no financial data routes. |
| Demo registry | Uses a foreign key to one explicitly managed organization. | Stores reproducible fixture dimensions and seed. Reset applies only to the registered demo tenant. |

```mermaid
erDiagram
    ORGANIZATIONS ||--o{ CUSTOMERS : owns
    ORGANIZATIONS ||--o{ DEPARTMENTS : owns
    ORGANIZATIONS ||--o{ ROLES : defines
    ROLES ||--o{ USERS : assigns
    CUSTOMERS ||--o{ CONTRACTS : signs
    CUSTOMERS ||--o| CUSTOMER_REGISTRY : registers
    CONTRACTS ||--o| CONTRACT_REGISTRY : registers
    CONTRACT_REGISTRY ||--o{ CONTRACT_AMENDMENTS : amends
    CONTRACT_REGISTRY ||--o{ CONTRACT_RENEWALS : renews
    CONTRACT_REGISTRY ||--o{ BILLING_SCHEDULES : schedules
    BILLING_SCHEDULES ||--o{ BILLING_TERMS : specifies
    BILLING_SCHEDULES ||--o{ SERVICE_DELIVERIES : fulfills
    CONTRACT_REGISTRY ||--o{ INVOICES : bills
    INVOICES ||--o{ INVOICE_LINES : contains
    BILLING_SCHEDULES ||--o{ INVOICE_LINES : applies
    CUSTOMER_REGISTRY ||--o{ PAYMENTS : pays
    PAYMENTS ||--o{ PAYMENT_ALLOCATIONS : funds
    INVOICES ||--o{ PAYMENT_ALLOCATIONS : settles
    PAYMENTS ||--o{ REFUNDS : returns
    INVOICES ||--o{ CREDIT_NOTES : credits
    ORGANIZATIONS ||--o{ DATA_IMPORTS : owns
    DATA_IMPORTS ||--o{ IMPORT_VALIDATION_ERRORS : rejects
    DATA_IMPORTS ||--o{ IMPORT_FOUNDATION_ROWS : traces
    DATA_IMPORTS ||--o| IMPORT_BATCH_EVENTS : audits
```

The authorized quality report counts accepted and rejected imports and
reconciles per-invoice line totals and per-payment allocation totals.
It reports accounting control balances and missing children. Exposure
classification is a later phase.

## Phase 4 detection architecture

An authorized offline service reads one organization's dated source
records while holding its existing import lock. Pure rule functions
produce findings with monetary inputs and source lineage. A run
fingerprint combines the visible source snapshot, rule versions and
parameters. Stable tenant-scoped finding identities link observations
across snapshots without replacing previous evidence. Detection leaves
the financial source rows intact. The independent evaluation reads the
Phase 3 manifest only after the detection service has returned.

### Offline execution and run retrieval

From `backend`, set `DATABASE_URL`, apply the Alembic head migration
`d41a0f1d0001`, then run `python -m app.detection ORGANIZATION_ID
--as-of YYYY-MM-DD`. A prompt requests an existing offline tenant
credential. The result includes a reproducible run ID and its evidence
observations. Run `python -m app.detection ORGANIZATION_ID --run-id HASH`
to retrieve saved evidence without recalculation.

The authenticated service serializes runs with the corresponding tenant's
imports. The run key is a SHA-256 digest of the tenant ID, dated source
snapshot digest, rule version and normalized parameters. The source
digest excludes internal organization IDs so equivalent snapshots can
be compared across environments. An identical request reuses the
existing run. A changed run keeps earlier observations intact and
reuses finding identities for the same rule and subject within a
tenant. Composite foreign keys prevent cross-tenant links. The latest
observation reflects the latest run's result, and absence from a new
snapshot does not close or dismiss a previous investigation. Financial
HTTP access remains disabled.

## Phase 6 interactive identity boundary

FastAPI owns web accounts, revocable sessions and explicit organization
memberships. Passwords use individually salted scrypt. Random session
tokens are stored only as SHA-256 digests with an eight-hour absolute
expiration. Logout deletes the session. Hosted HTTPS uses a Secure,
HttpOnly, SameSite=Strict, host-only cookie. Loopback HTTP is a
development exception. Set APP_ORIGIN to the exact public HTTPS origin
before serving the application outside loopback.

The Next.js server verifies sessions against FastAPI without caching.
The browser can reach only the named identity endpoints and existing
health proxies. Identity mutations require JSON and the exact configured
Origin before request validation. Organization operations derive the
account from its session and verify membership in the database. New
organization creation and its owner membership commit together, with
concurrent setup serialized by an account lock. Web accounts and sessions
are separate from offline import credentials. Full financial workflows
remain in Phase 7.

### Running and operating the foundation

For local Compose, copy `.env.example` to `.env`, set disposable
database credentials consistently and start `docker compose up --build`.
Open `http://localhost:3000` to match the default APP_ORIGIN. The
workspace is `/workspace`; unauthenticated requests go to `/login`.
A newly registered account goes to `/onboarding`. The component demo
at `/design-system` remains public and uses synthetic records.

For a hosted deployment, configure TLS and the exact HTTPS origin.
The API is an internal service behind the same-origin frontend proxy.
Known-account failed login attempts are limited to five per five-minute
lockout period. The local process limits simultaneous scrypt
operations. Public deployments need gateway-level abuse controls and
an account verification, recovery and administration policy. This
phase has no email verification, password reset, MFA, invitations or
role-management endpoints. There is no self-service path to join an
existing organization, and setup never accepts a client-supplied role.

## Phase 7 financial workspace boundary

The private workspace API is rooted at `/workspace/organizations/{org}`.
The browser reaches it through specific same-origin proxy mappings.
Every request verifies the interactive session and organization
membership. Owner-only writes recheck permission under database locks.
The shared organization lock serializes imports, detection and
investigation mutations. The API invokes engine and ingestion
primitives internally and keeps offline credentials outside the browser.

Migration `a71a0f1d0001` adds case reviews, corrective actions, verified
recoveries and actor-attributed audit events. Historical observations
stay immutable and confirmation references the reviewed observation.
Verified recovery requires an issued corrective invoice for the case
schedule, a received payment for its customer, and a valid funded
allocation. Allocations and corrective invoices cannot be reused
across cases. Confirmed and verified amounts come from separate records.
Migration `a71a0f1d0002` records schedule scope for positive decisions
and backfills existing Phase 7 cases. Its cross-run check prevents a
later rule classification from reserving an already confirmed schedule.

### Interactive financial contracts

| Resource under the organization root | Operations |
| --- | --- |
| `overview` | Current reporting run, explicit cash/exposure buckets, case priorities, import freshness and actor-attributed activity |
| `findings`, `findings/{id}`, `findings/{id}/history` | Filtered register, confirmed exposure linked to its reviewed observation, current review, and paginated audit history |
| `findings/{id}/{transition,assignment,notes,evidence-review,corrections,recoveries}` | Owner-only mutations. Confirmation checks the latest case observation and its exposure. Settlement attestation links persisted receipt, allocation and corrective invoice. |
| `recoveries` | Verified event register, confirmed and remaining amounts |
| `records`, `records/document`, `records/related` | Scoped customer, contract and evidence reads and related records |
| `imports`, `imports/errors`, `imports/quality` | Import history, failed-row evidence, reconciliation controls, dry-run and confirmation. Upload JSON contains source table, filename, base64 file, optional source-to-target mapping and explicit confirmation. The decoded file limit is 10 MiB. |
| `runs` | Deterministic run history, recent failed attempts and rule catalog. Owner execution takes reporting date, both grace periods, discount basis points and minimum variance. An identical run reuses its saved result. |

Amounts cross the API boundary as decimal strings. Browser mutations use
the existing same-origin JSON checks and authenticated session cookie.
The browser never receives operator credentials. Read histories use
bounded pages. Dossier shortcuts show at most 20 recent items per list.

Recovery is verified from imported source records available at review
time. The phase provides no independent bank connector or reversal
workflow. A received payment must be traced to a funded allocation on a
distinct, case-linked corrective invoice. An existing claim or
unreconciled receipt, invoice or possible duplicate is rejected.

Migration `a71a0f1d0003` persists completed snapshot status. The browser
indicates work in progress while the synchronous request runs. An engine
error rolls back its snapshot and records an actor-attributed failure,
including its policy, rule version and timestamp. Recent failures are
visible in the detection workspace.

## Phase 8 reporting snapshots

Report creation runs under the existing organization write lock. A
report saves one bounded payload of database projections, including the
selected detection run, an explicit operational cutoff, and exportable
source references. Subsequent reads and exports use that payload.
Historical projections use recorded decisions through the detection
completion time. Current projections freeze decisions at creation.

The organization report endpoints provide paged lists, a saved report
with paged evidence sections, and attachment downloads generated from
the immutable payload. Reports cap a section at 2,000 records, the
snapshot at 5 MiB and exports at 10 MiB. PostgreSQL report transactions
use bounded statement and lock waits. Report creation and recovery
reconciliation require owners. Members can read and download saved
reports. Export audit entries record the downloading actor and report.

Migration `a81a0f1d0002` adds the recovery adjustment ledger. The
organization lock serializes adjustment recording and report
snapshots. Separate historical cutoffs preserve gross settlement
evidence while accounting for adjustments actually recorded by that time.

## Phase 10 deployment

The active configuration runs Caddy, standalone Next.js and FastAPI
in one Render Free Docker web service. Render terminates HTTPS and
Caddy listens on the assigned public service port. FastAPI and
Next.js bind to loopback. Render's health probe reaches FastAPI's
schema-aware readiness through Caddy. Startup validates the exact
HTTPS origin, invitation credentials, listener and direct Neon
connection before Alembic runs. PostgreSQL uses verify-full TLS
and required channel binding. The [Render and Neon runbook](deploy/CARD_FREE.md)
covers the active release and its acceptance checks.

The historical production Compose stack places a Caddy HTTPS gateway ahead of a
standalone Next.js server. The release preserves the browser's
same-origin proxy and uses a separate access gate for invited demo
viewers. FastAPI and PostgreSQL remain on private networks. Alembic
runs as a separate service before API startup. Production readiness
checks the database revision against the packaged migration head.
The operator runbook covers TLS provisioning, deploy credentials,
snapshot validation, rollback and synthetic tenant setup.
