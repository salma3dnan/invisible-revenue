# Project status — 2026-12-11

## Current checkpoint — public portfolio demo

The owner reports the existing Render deployment is live, with the
landing page and invitation gate responding. Phase 10 now includes
a password-free public demo at `/demo`. The demo uses a generated
synthetic snapshot and browser-local filters with no writable session.
The workspace, account APIs and financial APIs remain behind the
existing private access controls. Public demo mutations are denied
at the gateway. The active deployment remains Render Free and Neon Free.

All four [Phase 10 CI jobs](https://github.com/salma3dnan/invisible-revenue/actions/runs/48787240973)
passed on `c414631bfa847e3f68f757f596930e0594ecc300`. Deploy that SHA
using **Manual Deploy → Deploy a specific commit** in the existing
Render service. Repeat the anonymous browser checks on the live
hostname and confirm the private gate. Phase 11 awaits explicit
acceptance of Phase 10.

## Earlier recovery checkpoint — Phase 10

The active branch is `phase10-deployment`. The owner reports that
correcting the Render database connection resolved startup validation on
`7949d9f6b63120df443556efa74ff58994280b9f`. The live service connected to
Neon and upgraded to `a81a0f1d0002`. A subsequent restart required no
further migrations. Next.js started on loopback. Caddy then failed with
`Operation not permitted` and the startup shell returned 126, including
on restart.

The stock Caddy binary is mode 0755 and carries
`cap_net_bind_service=ep`. A local Docker build confirmed that a direct
cross-stage copy preserves the capability. The stock binary reproduced
exit 126 as UID 65534 with all capabilities dropped and no new
privileges. A byte copy to a fresh file removed the capability and the
same binary ran under those restrictions. The Render Dockerfile now
packages that copy. The restricted CI check covers binary execution,
readiness, the gated proxy and persisted login after restart.

The next action is to deploy
`e96712065ba80a66c85782cfcf9da4212b459b4e` with **Manual Deploy → Deploy
a specific commit** in the existing Render service. The [restricted
Render job](https://github.com/salma3dnan/invisible-revenue/actions/runs/48749598616/job/149861747531)
passed on that exact SHA. Keep the live environment and Neon database intact.
Public readiness, hosted browser and tenant checks, off-host backup and
restore, and plan and cost evidence remain open. Phase 11 awaits
explicit acceptance of Phase 10.

The sections below record historical checkpoints.

## Authorized scope
Foundation preservation, backup verification, GitHub access diagnosis, and rerun of existing tests/migration only. **No next-phase development authorized.** Architect review pending.

## Existing foundation
- Verified original local commit: `204196ebb26cf7aa48978d9c3ac9092b69c0cc03` (`Initialize documented technical foundation`). The original commit contains 29 tracked files and all eight required root documents: `AGENTS.md`, `PRODUCT_SPEC.md`, `ARCHITECTURE.md`, `DESIGN_SYSTEM.md`, `FINANCIAL_RULES.md`, `IMPLEMENTATION_PLAN.md`, `PROJECT_STATUS.md`, and `TEST_REPORT.md`.
- Existing implementation left intact: FastAPI health endpoint, initial Organization/Customer/Contract SQLAlchemy models, Alembic migration `b02151f4a9df`, Next.js scaffold, CSS tokens, Docker Compose configuration, requirements and project directives.
- Verified predecessor backup `invisible-revenue-foundation.zip`: ZIP integrity valid, 29 committed source files present and byte-for-byte identical to `204196e`, all eight root docs and readable `.git` history present. `git fsck --full` passed on an extracted copy. The predecessor ZIP did not preserve executable file modes on three Alembic template files; no content changed.
- Follow-up archive `invisible-revenue-foundation-verified.zip` is generated after these report updates and a focused documentation commit. It includes the `.git` history, original commit and the verification reports.

## Security and repository inspection
- Compared tracked source against the original commit. Initial working tree clean; `git fsck --full` and `git diff --check` passed. No pre-existing uncommitted changes to overwrite.
- Scanned original archive and tracked repository content for common private-key/token formats and suspicious hard-coded secrets; no matching secret indicators. No real `.env` file, `node_modules`, `.next`, `__pycache__`, `.pytest_cache`, `.venv`, or `.pyc` files in the ZIP.
- `.env.example` explicitly contains `POSTGRES_PASSWORD=local_dev_only` and a corresponding local example DATABASE_URL. These are demonstrative values, not verified production credentials. They **must not** be used in deployed environments. Automated scanning is not a guarantee that all secrets are absent.

## GitHub persistence blocker
- Official GitHub connector authenticated as `shifaalnakhlani-eng`, whereas target repository is owned by `salma3dnan` (`https://github.com/salma3dnan/invisible-revenue`).
- Repository metadata: public, default branch `main`, size 0, permissions `pull: true`, `push: false`, `admin: false`. No authorized GitHub write capability in this session. **Nothing was uploaded or pushed.**
- Connector lists an installation for `shifaalnakhlani-eng`; owner/repository authorization must be granted through the official GitHub connection by an authorized account, without supplying tokens in chat. Official setup: `https://github.com/apps/chatgpt-codex-connector/installations/select_target`.

## Verification and remaining work
- Existing FastAPI test passed (1/1) with `python -m pytest -q`.
- Existing Alembic upgrade ran successfully against a fresh temporary SQLite database. `alembic current` returned `b02151f4a9df (head)`, and SQLite contained `organizations`, `customers`, `contracts`, and `alembic_version`.
- PostgreSQL migration, Docker, frontend install/build, live-browser verification, real API persistence and all financial detection features remain unverified/not yet implemented.
- Next authorized action: architect review of preserved foundation and GitHub authorization; do not start the next development phase.


## GitHub reconnection and persistence check — 2026-12-10 (supersedes prior connection diagnosis)
- Official GitHub connector account explicitly selected: `salma3dnan` (GitHub user ID `209233319`). Authentication confirmed by GitHub `get_user_login`.
- Repository `salma3dnan/invisible-revenue` permissions under this connection: `admin: true`, `maintain: true`, `pull: true`, `push: true`, `triage: true`. Collaborator lookup returned `admin`. **The earlier write-permission blocker has been resolved.**
- The remote repository is still empty: GitHub Git references and repository commits REST endpoints both returned HTTP 409 `Git Repository is empty.` No remote head or commit SHA can be verified.
- **Unresolved exact-history transport blocker:** the container's native Git transport cannot resolve `github.com` (`Could not resolve host: github.com`), and there is no configured authenticated Git remote transport. The available official GitHub connector exposes Git object creation (`create_blob`, `create_tree`, `create_commit`) but no `git push` or raw existing commit-object import. Its `create_commit` operation cannot specify the original author/committer metadata and timestamps, so using it would create replacement commits with different SHAs instead of preserving `204196e` and `984ab04`. No such rewrite or replacement was attempted.
- **Persistence outcome:** GitHub authentication and authorization verified; exact-history GitHub upload **not performed**. The local foundation and both original commits remain intact. Do not claim GitHub persistence.
- The existing 29 tracked files and all eight root documents are preserved. This report-only follow-up is an additive commit and does not modify either original commit or product implementation.
- Next authorized task: use an authenticated Git-capable environment to push the original history without force/rebase/rewrite; verify remote SHA, full tree, and required documents. Stop for architect review rather than begin the next development phase.



## 2026-12-10 — Foundation development continuation (supersedes old GitHub blockers)
**Authorized scope:** Complete and test the existing technical foundation; no next major development phase. **Source of truth:** GitHub `salma3dnan/invisible-revenue`, baseline remote `main=0c869f7532fdc9f4dbb394f257ac84af5e1e066d`. The original `204196e` commit and eight mandatory documents were independently verified on the remote before modifications. Historical assertions that this repository is empty or lacks write access are obsolete.

**Implementation:** Explicit `DATABASE_URL`, lazy database engine/session helper, `GET /health/ready` safe 503 response, app-configured Dockerfiles and Compose health-dependencies, a GitHub Actions PostgreSQL-backend/Next.js-frontend CI definition, frontend TypeScript/Next.js configuration, restrained editorial foundation-only shell, tests of monetary NUMERIC typing and initial SQLite schema/migration round-trip, and updated foundation docs and visual/asset research. Existing initial Alembic migration and original financial methodology unchanged. No real customer records, detections, payments, authentications or recovered money have been implemented or claimed.

**Observed tests and blockers:** `python -m pytest -q` passed 8 tests; SQLite upgrade/downgrade passed; Python compileall and YAML parse passed. `npm install` failed with `EAI_AGAIN registry.npmjs.org`; no frontend build/browser verification. Docker and PostgreSQL server are absent locally; PostgreSQL/Compose services are configured, not executed. CI result must be checked on GitHub after publication. Photography not acquired or licensed for use. Contract multi-tenancy and user authentication are incomplete and require a future separately approved migration/security phase. Local native `git push` still fails DNS, so changes are to be committed to existing history through the connected official GitHub connector and independently checked.

**Checkpoint:** Pending infrastructure and build verification, then architect review. Do not advance into data engineering on this evidence alone.


### Remote CI verification — 2026-12-10 (post-publication)
GitHub Actions [run 48473238475](https://github.com/salma3dnan/invisible-revenue/actions/runs/48473238475) completed **success** for remote commit `f85efc47b6ec2b04ee34fb017bf314d08148f8d5`. Both `frontend` (npm install, Next.js build and TypeScript check) and `backend` (pytest and PostgreSQL 16 migration/readiness checks) jobs reported success. These are independently verified GitHub-hosted executions, superseding prior 'CI pending' status. Local npm and Docker limitations remain. Docker Compose live startup and browser screenshots are **not yet verified**, and Phase 2 acceptance remains pending those checks and architect review.

## Phase 2 FINAL ACCEPTANCE — 2026-12-10 — submitted for senior architect sign-off

**Authorization / scope:** Acceptance and stabilization of the existing Phase 2 foundation only. No Phase 3 data engineering, detection engine, production deployment, full application screens, account authentication, or organization data isolation was developed or claimed. The source of truth is GitHub `salma3dnan/invisible-revenue`, branch `main`. Original commit `204196ebb26cf7aa48978d9c3ac9092b69c0cc03` remains an ancestor; before this documentation-only commit the remote HEAD is `203259ba80ec1f7b63ae6a527f52da22ab90e150`. All eight mandatory root documents and both original directives were read, as were Compose, Dockerfiles, API/config, migration, frontend and CI.

**Verified real infrastructure and UI:** [Phase 2 Compose + browser run 48475397783](https://github.com/salma3dnan/invisible-revenue/actions/runs/48475397783), head `265d380eec114c7d524e60ff63e775f0390bd34b`, `completed/success`, Ubuntu 24.04 runner. `docker compose up --build -d` successfully built and started PostgreSQL 16, FastAPI and Next.js; `/health` and `/health/ready` returned valid HTTP 200 results; Alembic current `b02151f4a9df (head)`; PostgreSQL `contracts` relation queried; web served HTTP 200 and its read-only same-origin `/api/health` and `/api/ready` proxy successfully reached FastAPI. `docker compose down` followed by `docker compose up -d` verified safe restart with existing data volume; CI ended with an explicit disposable `docker compose down --volumes --remove-orphans`. These assertions are specific to the GH-hosted disposable development stack, **not a production deployment**.

**Visual and accessibility checks:** Playwright loaded the actual Next.js page in Chromium on desktop 1440×900 and mobile 390×844. No uncaught browser errors, console errors or horizontal overflow; one main landmark, header/footer, one H1, named home link, English document language and accurate archival palette. Approved Newsreader and IBM Plex Sans font faces self-hosted and detected. Development indicator suppressed. Latest **real screenshots** were reviewed and committed by the successful workflow as `203259ba80ec1f7b63ae6a527f52da22ab90e150`: `docs/design/screenshots/desktop-1440x900.png` (1440×988 full-page PNG; 68,715 bytes) and `docs/design/screenshots/mobile-390x844.png` (390×915 full-page PNG; 44,648 bytes). No synthetic/AI-generated screenshots or photography.

**Regressions:** [Foundation run 48475397754](https://github.com/salma3dnan/invisible-revenue/actions/runs/48475397754) on the same source commit `265d380eec…` completed **success** for backend PostgreSQL migrations, readiness, eight pytest tests, Next.js production build and TypeScript. Local Python 3.13.5 environment independently passed 8 tests and SQLite Alembic upgrade/downgrade. Remote acceptance/source commits were reviewed using GitHub compare, and no original history was rewritten or force-pushed.

**Local limitations / non-product findings:** This specific local checkout is still based on `0c869f7` with 27 pre-existing uncommitted earlier-foundation changes; nothing was reset, discarded or overwritten. The correct GitHub origin was configured, but `git fetch --no-tags origin main` failed `Could not resolve host: github.com`; local branch is **not synchronized**, despite remote persistence being independently verified. This local runtime has no Docker or PostgreSQL executable and cannot install Next.js dependencies offline (`ENOTCACHED`); acceptance took place in GitHub Actions. A full WCAG audit, deployed/prod security controls and multi-page navigation are out of this foundation gate. `frontend/package.json` still has an unpinned dependency graph/no committed lockfile; stabilize before production. CI and `.env.example` contain **disposable example-only test passwords**, not production secrets; one historical backend CI log exposed a CI demonstration password. Replace test values before any non-disposable use; secret-pattern searches do not prove complete absence. Authentication and tenant isolation remain **not implemented** and must gate later access to financial data.

**Recommendation:** Engineering acceptance criteria for the scoped technical foundation now **PASS in GitHub's Docker-capable runner**, with original Git history and genuine screenshot evidence preserved. Recommend **Phase 2 technical acceptance, subject to formal senior architect review/sign-off**. Do not start Phase 3 without that approval; local workspace synchronization and future production security/data-isolation work remain explicit follow-ups.

## Phase 3 development branch (not accepted)
Foundation model tests now explicitly create only the three foundation tables; migration tests assert exact foundation and expanded schema. Transactional ingestion and tenant enforcement remain incomplete. Main remains at the accepted Phase 2 baseline. CI verification pending.

## Phase 3 ingestion checkpoint

Authorized branch is `phase3-data-engineering`. The accepted Phase 2
baseline remains `f20df5c`. GitHub reported both baseline workflows
successful on `a9573d4` (runs 48479295696 and 48479295708).

The offline CSV/XLSX importer now supports explicit source-to-canonical
column mapping and records rejected batches with sanitized row evidence
after rolling back all financial writes. Dry runs leave no evidence or
financial writes. This checkpoint requires no migration, so the head is
`c31a0f1d0001`. The financial importer still requires a trusted
database operator and has no HTTP entry point.

Resume from the latest published Phase 3 branch head. Outstanding work
includes database-level registry ownership, trusted tenant context,
normalized financial relationships, complete anomaly and legitimate
scenario fixtures, full source lineage and import history, and final
PostgreSQL and browser acceptance evidence. Phase 4 requires architect
acceptance.

## Phase 3 fixture and registry ownership checkpoint

The ingestion checkpoint is published at
`0d107e0a6969068c9b31d8c7bfc8c1cb1b8d7c13`. Foundation run
48480539941 and Compose/browser run 48480540038 passed.

The generator now emits explicit amendment, discount approval, and
credit-note sources, four anomaly families, and legitimate examples
with an independent manifest. Set `--customers` and `--contracts` for
small samples. The PostgreSQL ownership migration head is
`c31a0f1d0002`. SQLite remains a smoke-test dialect and does not install
the registry triggers. Existing registry ownership mismatches block
the PostgreSQL upgrade so an operator can resolve them without data loss.

Remaining Phase 3 work includes fully normalized business relationships
and statuses, organization-scoped foundation contract keys, trusted
per-tenant actor authorization, complete import lineage and history
access, and independent reconciliation of all legitimate scenarios.
Financial routes remain inaccessible through HTTP. Do not proceed to
Phase 4 before architect acceptance.

## Phase 3 contract ownership checkpoint

The fixture and registry checkpoint is published at
`387fb51b0966ab336b0e0a09054535905392dccc`. Foundation run 48481013031
and Compose/browser run 48481013038 passed.

Migration `c31a0f1d0003` now derives existing contract owners from their
customers and enforces the pairing with a composite foreign key.
Contract references are unique within each organization. The migration
rejects downgrade when cross-organization duplicate references would
violate the previous global constraint. PostgreSQL continues to support
existing inserts that omit the organization and identify a valid customer.

Continue remaining Phase 3 work on `phase3-data-engineering`. Prioritize
authenticated tenant grants, detailed financial record modeling, and
complete import lineage and status querying. Financial routes remain
disabled. Phase 4 remains subject to senior architect acceptance.

## Phase 3 offline credential and lineage checkpoint

Contract ownership checkpoint `13f7ad65ee7309f8b74b15133664dde8c3511369`
passed the local PostgreSQL suite (20 tests) and GitHub Foundation run
48481348244. Compose/browser run 48481348266 was still running during
checkpoint preparation.

Migration head `c31a0f1d0004` adds expiring, revocable tenant import
credentials and batch-to-row lineage for newly imported customer and
contract records. Tenant import and history calls require a valid
credential for the requested organization. History uses bounded keyset
pagination. Operator access and application database access remain
privileged. No HTTP financial routes are exposed.

Remaining work includes detailed normalized fields and timestamps
for renewals, refunds, departments, users, roles and audit events,
explicit due dates and exception records for grace periods and payment
arrangements, validation that reports every rejected row, and enforcing
complete cross-source consistency. Phase 3 remains open.

## Phase 3 normalized exception source checkpoint

The offline credential and lineage checkpoint is published at
`7c3ea03a90492a0d2c184fec5379b0b5eaf895ed`. Its PostgreSQL-backed
suite passed 21 tests and Foundation run 48481653294 passed.

Migration `c31a0f1d0005` adds tenant-scoped billing terms, approved
service-cancellation evidence, applied invoice discounts and documented
payment arrangements. The synthetic sources now represent those facts
without anomaly labels. The fixture reconciliation compares separately
queried PostgreSQL evidence with the ground-truth manifest. The parser
persists up to 100 row-level lexical or field validation errors per
rejected import. A database constraint failure still stops at the
first failing write.

Remaining Phase 3 work includes operational directory and audit
lifecycle details, a reproducible demo seeding/reset workflow and a
final acceptance review.

## Phase 3 managed demo checkpoint

Source normalization checkpoint `a751a3994e609dbc9a23570025b4144851dcc260`
is published. Migration `c31a0f1d0006` adds the synthetic demo registry.
The operator CLI creates, seeds and resets explicitly marked demo
tenants. Both reset and seeding reject ordinary organizations.

Pending acceptance items include directory and audit modeling plus
final CI results and handover acknowledgement.

## Phase 3 directory, audit and data quality checkpoint

The managed demo checkpoint is published at
`b600658fa8f7aaabdf3b0e680b390a43d45a9716`. Migration
`c31a0f1d0007` adds organization-scoped user and department profiles,
department assignments, role permissions and timestamped import audit
events. The offline quality report requires the same tenant credential
as import history and independently summarizes invoice-line and
payment-allocation controls. The architecture document now includes
the entity relationships and a data dictionary.

To resume, check out the latest `phase3-data-engineering` commit,
migrate a disposable PostgreSQL 16 database to head and run the
backend suite with `PHASE3_TEST_DATABASE_URL` set. The architecture
document includes commands for demo creation, seed and reset.

Phase 3 acceptance needs the architect's review. GitHub reported
`main` as unprotected while its commit remained the accepted Phase 2
baseline. Preserve the branch boundary. Financial HTTP routes and the
Phase 4 detection engine remain outside this implementation.

## Phase 3 handover for senior architect review

- **Authorized phase and branch:** Phase 3 on `phase3-data-engineering`.
- **Verified implementation:** [`459f43627e6d6d1c7d63868811b4083095b47089`](https://github.com/salma3dnan/invisible-revenue/commit/459f43627e6d6d1c7d63868811b4083095b47089)
  contains all seven published implementation checkpoints.
- **Database head:** `c31a0f1d0007`. The two prior revisions and their
  source history were preserved.
- **Verification:** [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482806584)
  and [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482806609)
  completed successfully. See TEST_REPORT.md for specific evidence.
- **Production baseline:** `main` points to the accepted
  `f20df5c2fefec517693ecc83ec72537b6a83dada` commit. GitHub reported
  `protected: false` and no effective branch rules. The branch settings
  and ref were left as found. The branch protection requirement remains open.
- **Security and operational limits:** The credential-based service is
  offline and expects a trusted application database connection.
  Directory roles are modeled and are separate from offline import
  credentials. Exact row lineage for imports predating `0004` is
  unavailable. Rejected parser evidence is capped at 100 row errors.
  A constraint failure records the first failing transactional row.
- **Resume:** Fetch the Phase 3 branch from GitHub. Read this file and
  TEST_REPORT.md. Run `python -m alembic upgrade head` from `backend`
  against a disposable PostgreSQL 16 database. Set
  `PHASE3_TEST_DATABASE_URL` to the same disposable database and run
  `python -m pytest -q`. The seed workflow is in ARCHITECTURE.md.
- **Next authorized action:** Senior architect review of the Phase 3
  implementation and verification. Phase 4 awaits explicit approval.

## Phase 4 authorization and billing rules checkpoint

The senior architect accepted Phase 3 implementation `459f436` and
handover `82c76e8`. Work proceeds on `phase4-detection-engine`, created
from the handover commit. Rules A–C now calculate deterministic billing
and discount findings with Decimal values and source evidence. Payment
reconciliation, persistence, and full fixture evaluation are in progress.

## Phase 4 payment reconciliation and evidence checkpoint

Billing rules checkpoint `4ce70f177b54304276ffda64b333372f02877bc6` is
published. Rule D calculates invoice and receipt controls and preserves
separate monetary classifications for exposure, receivables and cash
reconciliation. Migration `d41a0f1d0001` adds authenticated, tenant-scoped
runs, finding identities and evidence observations. The offline entry
point is `python -m app.detection` from `backend`. Provide the
organization ID and either `--as-of YYYY-MM-DD` or `--run-id HASH`, then
supply the tenant credential at the prompt. The full test suite and
independent manifest evaluation are in progress.

## Phase 4 rule review and history checkpoint

Checkpoint `a0399b763c4e05c58c97e1f3a366afd965fa96cd` contains the
payment rules, offline run service and evidence migration. Rule version
`1.0.1` adds precedence for explicitly matched amendments, supports
invoice lines created before issuance, and recognizes only settled or
posted refund activity as a cash reduction. The architecture and
financial rules document thresholds, assumptions and review boundaries.

## Phase 4 portable fingerprint checkpoint

Implementation checkpoint `d45cdb667f58bd54d1ab31626755e5ccff0136eb`
passed both hosted workflows and the complete evaluation. Version
`1.0.2` makes source fingerprints portable by dropping database-local
organization IDs from the source digest. Run IDs remain tenant-specific.
The PostgreSQL regression passes with identical data loaded under two
different tenant IDs. The new checkpoint's hosted verification follows.

## Phase 4 handover for senior architect review

- Phase 3 was accepted at implementation `459f436` and handover
  `82c76e8`. The recovery branch `phase3-data-engineering` still points
  to the accepted handover. `main` remains at `f20df5c`.
- The final implementation under review is
  [`665c23d26ac82e3cba7e2c7e42dd748ea962a7e3`](https://github.com/salma3dnan/invisible-revenue/commit/665c23d26ac82e3cba7e2c7e42dd748ea962a7e3)
  on `phase4-detection-engine`. Detection rules use version `1.0.2`.
- Database head is `d41a0f1d0001`, a descendant of `c31a0f1d0007`.
  Evidence is separate from imported source tables. An observation
  retains the rule version, calculation, source row lineage and
  monetary classification for each run.
- Resume from the latest published Phase 4 branch. Use Python 3.12 and
  PostgreSQL 16. From `backend`, apply `python -m alembic upgrade head`
  against a disposable database, set `PHASE3_TEST_DATABASE_URL` for
  integration tests, and run `python -m pytest -q`. ARCHITECTURE.md
  documents offline credential-based execution and run retrieval.
- [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48488377508)
  and [Compose/browser acceptance](https://github.com/salma3dnan/invisible-revenue/actions/runs/48488377505)
  passed on the implementation commit. The independent evaluation
  reproduced 60 anomaly findings and left 105 legitimate cases clear.
- The Phase 4 report in TEST_REPORT.md includes the acceptance matrix
  and CI evidence. Financial rules are recorded in FINANCIAL_RULES.md.
  Financial HTTP endpoints and the complete Revenue Evidence Dossier
  remain outside this phase.
- Phase 5 awaits explicit senior architect acceptance.

## Phase 5 design system checkpoint

The senior architect accepted Phase 4 at implementation `665c23d` and
handover `fa3b94d`. Phase 5 branches from that handover. The internal
`/design-system` route presents synthetic examples and reusable archive
components. Local and hosted verification are in progress.

## Phase 5 handover for senior architect review

Phase 4 was accepted at handover `fa3b94d13de7f566f88e45cfc441f635eaf34c20`.
Phase 5 implementation `e6ff788c18bb972d497e002f2d59a8f0fb5dabf0` is on
`phase5-design-system`. The design system lives in the frontend and
provides a static, synthetic component reference at `/design-system`.
Run `npm install` and `npm run dev` from `frontend` to open the route.

Both final hosted workflows passed at the implementation commit.
[Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48490383982)
and [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48490383981)
include the Phase 4 financial regressions and Phase 5 showcase checks.

DESIGN_SYSTEM.md describes the tokens and component usage. TEST_REPORT.md
contains the acceptance matrix, browser evidence and CI links. Backend
source and historical data fixtures have no diff from Phase 4. Phase 6
awaits explicit senior architect approval.

## Phase 6 implementation checkpoint

Phase 5 was accepted at handover `e2f81a3`. Phase 6 work is on
`phase6-frontend-foundation`. The landing page, interactive accounts,
persistent onboarding, protected workspace, and bounded navigation are
implemented. The new migration is `f61a0f1d0001`. Final hosted
verification and production screenshots are in progress.

## Phase 6 handover for senior architect review

The accepted Phase 5 handover remains `e2f81a3`. Phase 6 implementation
[`0fefdbd7a1aa2e15f528741c1a0be398a27520b6`](https://github.com/salma3dnan/invisible-revenue/commit/0fefdbd7a1aa2e15f528741c1a0be398a27520b6)
is published on `phase6-frontend-foundation`. The database head is
`f61a0f1d0001`. Existing migrations, financial detection and datasets
were preserved. Main and Phase 3–5 refs are at their prior SHAs.

Use local Compose with `.env.example` as the template and open
`http://localhost:3000`. The public landing page links to sign-in, the
protected workspace and the synthetic component demonstration. New
interactive users set up their organization through `/register` and
`/onboarding`. See ARCHITECTURE.md for origin settings, session design
and operational boundaries. TEST_REPORT.md contains the acceptance
matrix, screenshots and CI evidence. Both the final
[Foundation](https://github.com/salma3dnan/invisible-revenue/actions/runs/48493657946)
and [Compose/browser](https://github.com/salma3dnan/invisible-revenue/actions/runs/48493657978)
workflows passed.

Phase 7 awaits explicit senior architect approval.

## Phase 7 API checkpoint

Phase 6 was accepted at `9b0b14f`. Phase 7 branches from that handover.
The authenticated financial workspace API, investigation and settlement
models, and migration `a71a0f1d0001` are implemented. Frontend
integration and final browser and hosted regression verification follow.

## Phase 7 workspace checkpoint

The API checkpoint `526ce8b9be4de3d8acdd412f046caeac383b8d98` passed
GitHub Foundation checks. All seven financial sections now use persisted
API data and the Phase 5 design system. Local Chromium completed import
preview and confirmation, deterministic detection, dossier review,
corrective invoice and verified settlement. The current branch includes
the full browser workflow for hosted Compose testing.

## Phase 7 accounting checkpoint

Migration `a71a0f1d0002` adds a guard against duplicate confirmation
when a later run reports the same billing schedule under a different
rule. The overlap regression passed on SQLite and PostgreSQL.

## Phase 7 handover for senior architect review

The Phase 7 core application is published on
[`phase7-core-application`](https://github.com/salma3dnan/invisible-revenue/tree/phase7-core-application)
at implementation
[`e89af6e53c083907e6ee16c9c60eeb8718a7b138`](https://github.com/salma3dnan/invisible-revenue/commit/e89af6e53c083907e6ee16c9c60eeb8718a7b138).
It branches from the accepted Phase 6 handover `9b0b14f`. GitHub refs
for `main` and Phases 3–6 match their pre-Phase 7 values.

The seven financial workspace sections use persisted tenant-specific
data. The browser uses the interactive session. Organization owners
perform imports, detection and case mutations. Members have read
access. Positive confirmation pins a reviewed observation and cannot
reserve a billing schedule already claimed in another snapshot. The
overview links confirmed exposure to its reviewed cases. Recovery
requires verified settlement against a documented corrective invoice.

The Alembic head is `a71a0f1d0003`. Follow the local Compose setup in
[README.md](README.md), register and create an organization, then use
`http://localhost:3000/workspace` to open it. The public landing page and
synthetic design reference remain available.

The [acceptance matrix](TEST_REPORT.md#phase-7-acceptance-matrix) records
the backend, PostgreSQL, frontend, hosted browser and financial checks.
The same report links genuine desktop and mobile captures. Recovery
verification uses the imported source records available at review time.
Bank reconciliation and post-verification reversals remain outside the
current application workflow. Detection executes synchronously.

Phase 8 awaits explicit senior architect acceptance.

## Phase 8 report snapshot checkpoint

Phase 8 branches from accepted Phase 7 handover `5c889b2`.
Migration `a81a0f1d0001` adds saved reports with tenant-scoped reads,
explicit reporting and decision cutoffs, and paged supporting records.
Exports, recovery reconciliation and browser integration are in progress.

### Phase 8 reporting and reconciliation checkpoint

The Reports and Audit history workspace routes now use persisted data.
Reports have scoped CSV and PDF downloads, and export audit events
record the actor and selected report. Migration `a81a0f1d0002` adds
append-only recovery adjustments. Current reports reconcile supported
source reversals before capture and show ambiguous evidence for review.
Final hosted regression and screenshot verification are in progress.

## Phase 8 handover for senior architect review

The reporting and reliability work is published on
[`phase8-reporting-reliability`](https://github.com/salma3dnan/invisible-revenue/tree/phase8-reporting-reliability).
The [tested implementation](https://github.com/salma3dnan/invisible-revenue/commit/6ff1e615ebf63ab37adae9d1219af58e113f03ff)
descends from accepted Phase 7 handover `5c889b2`. The migration head
is `a81a0f1d0002`.

Reports freeze run context and operational cutoffs. Owners create
reports and reconcile substantiated settlement changes. Members read
and download saved reports. Exports record a tenant-scoped audit
event. Use the Compose setup in [README.md](README.md) and navigate
to Reports, Recovery or Audit history in an organization workspace.

The [Phase 8 acceptance matrix](TEST_REPORT.md#phase-8-acceptance-matrix)
links hosted verification, the accepted financial fingerprint,
known limitations and the screenshot gallery. Phase 9 awaits
explicit senior architect acceptance.

## Phase 9 financial QA checkpoint

Phase 9 starts at the accepted Phase 8 handover `7ab9e8e` on
`phase9-quality-assurance`. The first regression reproduced a
future-dated refund incorrectly blocking a currently funded recovery.
Recovery verification now excludes allocations, credits and refunds
outside their eligible posting windows. The accepted financial
fingerprint and control totals are explicit assertions in PostgreSQL CI.

The QA workload imported 64,135 source rows and reproduced the
accepted fingerprint. Reports recovered after a controlled lock
timeout. The frontend now uses a committed npm lockfile with the
patched PostCSS override for CI and Docker.

## Phase 9 handover for senior architect review

The QA work is published on
[`phase9-quality-assurance`](https://github.com/salma3dnan/invisible-revenue/tree/phase9-quality-assurance)
at [implementation `ff0907c`](https://github.com/salma3dnan/invisible-revenue/commit/ff0907cde28215f63873b90cfb7ac4c9bfb5885b),
from accepted Phase 8 handover `7ab9e8e`. The Alembic head remains
`a81a0f1d0002`. The release QA fixes cover recovery date boundaries,
corrective invoice dates, distinct dossier landmarks and the locked
PostCSS version.

The [Phase 9 acceptance matrix](TEST_REPORT.md#phase-9-acceptance-matrix)
contains hosted runtime evidence, exact reconciliation figures,
performance measurements, the findings register and final screenshots.
Deployment preparation awaits explicit Phase 10 approval.

## Phase 10 — Deployment recovery checkpoint

The existing `phase10-deployment` branch was recovered at accepted handover
`9e55d73da07f8576405620fffa0600ca2af4bc82` with no Phase 10 changes.
The first release candidate adds a production Next.js image, an HTTPS
gateway with a separate demo access gate, private FastAPI and PostgreSQL
networks, an explicit Alembic job and schema-aware readiness. The
release requires a canonical HTTPS origin at startup and logs request
outcomes without query strings, credentials or request bodies.

No hosting connection or deployment secrets were present in the selected
Cloud environment. Pending work at this checkpoint includes release
automation, backup/restore and rollback verification, PostgreSQL and
TLS browser smoke tests, and an authorized host and public DNS.
The next action is to exercise the production stack on disposable
infrastructure and publish evidence. Phase 11 remains outside scope.

### Release automation checkpoint

Published production stack baseline `5e3d46a310dca7292a9605e7cec3da86e9218871`.
The current candidate adds exact-revision release automation, a GitHub
Actions gate, a pre-release backup, isolated restore verification and
a host operator runbook. Standalone output passed the local Next.js
build and TypeScript check. No changes to the accepted financial code
or schema head were made. The next action is to verify the published
CI run and obtain a host and DNS for a public-certificate release.

### HTTPS and financial regression evidence

The Cloud test stack reproduced the accepted 60 findings and 105
legitimate controls on PostgreSQL 16. All 60 backend tests passed on the
migrated disposable database. The HTTPS browser suite completed against
Next.js, FastAPI and PostgreSQL. A custom-format PostgreSQL backup
restored successfully to a separate disposable database. Selected
browser captures are committed with the test report.

The landing page and design reference remain public in the release
configuration. Account and workspace routes require the demo gate.
The exact next action after production-stack CI is green is to
provision an authorized Linux host and public DNS with the credentials
described in [the deployment runbook](deploy/README.md), then dispatch
the release and verify the actual hosted URL. The deployment and
external acceptance remain open. No Phase 11 work has started.

## Zero-cost hosting continuation

The architect accepted deployment preparation at `9b9c3a6`. One OCI
Always Free ARM VM with free Duck DNS and Caddy remains the selected
candidate. See [zero-cost hosting](deploy/FREE_HOSTING.md) for current
limits, fallback evaluation and the exact access handoff. No OCI
identity or deployment secrets were available. The next action is
to obtain authorized tenancy access and confirm A1 capacity and the
zero-cost estimate in its home region, then provision and verify the
external synthetic demo. Phase 11 remains outside scope.
