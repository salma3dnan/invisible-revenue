# Test report — 2026-12-10

## Scope and environment
Foundation-only preservation checkpoint. Python runtime with installed pytest/FastAPI/SQLAlchemy/Alembic; fresh temporary SQLite database for migration smoke test. No PostgreSQL server or Docker executable available in this environment.

## Executed verification
| Check | Command / method | Result |
|---|---|---|
| Original commit | `git show -s --format='%H %P %s' 204196e`; `git ls-tree -r --name-only 204196e` | **Passed**: `204196ebb26cf7aa48978d9c3ac9092b69c0cc03`, 29 tracked source files |
| Original working tree | `git status --porcelain=v1` before changes | **Passed**: clean |
| Git object integrity | `git fsck --full --no-reflogs` | **Passed** |
| Original ZIP integrity | `unzip -t ../invisible-revenue-foundation.zip` | **Passed**: no ZIP errors |
| ZIP source identity | Compare each of 29 archived tracked files against `git show 204196e:<path>` | **Passed**: none missing or different |
| Archive history | Extract original ZIP; `git rev-parse HEAD` and `git fsck --full` | **Passed**: original commit readable, integrity valid |
| Required documents | Check ZIP listing for 8 named root documents | **Passed**: 8/8 |
| Secret and build artifact scan | Enumerate ZIP entries and scan text for common private-key/token/credential formats | **Passed with limitations**: no suspicious matches; no real `.env`, caches or build directories found; `.env.example` includes documented local-only placeholder `local_dev_only` |
| Backend health test | `cd backend && python -m pytest -q` | **Passed**: 1 test in 0.27s |
| Initial migration | `DATABASE_URL=sqlite:///<fresh temp db> python -m alembic -c alembic.ini upgrade head` | **Passed** |
| Migration version | `DATABASE_URL=sqlite:///<same db> python -m alembic -c alembic.ini current` | **Passed**: `b02151f4a9df (head)` |
| SQLite schema | Query `sqlite_master` and `alembic_version` | **Passed**: organization/customer/contract tables and version table |
| Diff whitespace | `git diff --check` | **Passed** |

## Not executed / not claimed
- PostgreSQL-specific migrations and integrity tests; Docker Compose startup; frontend dependency installation/build; Playwright/browser screenshots; security penetration tests; financial calculation/detection tests; live API/database integration and deployment.
- No GitHub push or remote build/test. Current GitHub connection reports `push: false` for `salma3dnan/invisible-revenue`.

## Findings and limitations
- Original ZIP extraction altered executable permissions (not file bytes) on `backend/migrations/README`, `backend/migrations/env.py`, and `backend/migrations/script.py.mako`. Updated backup packaging preserves file permissions.
- Initial schema is a foundation only, not a complete operational data model. SQLite smoke testing cannot substitute for PostgreSQL testing.
- Pattern-based secret scanning cannot prove the absence of all secrets; the `local_dev_only` demonstration password must be replaced for any deployed environment.
- The updated verification archive is created and tested after committing these documentation changes; the finalized archive name and SHA-256 are reported in the completion response.


## GitHub persistence follow-up verification — 2026-12-10
| Check | Method | Observed outcome |
|---|---|---|
| Connected identity | Official GitHub `get_user_login` with `salma3dnan` account | PASS: `salma3dnan` (ID `209233319`) |
| Repository write permission | Official GitHub `get_repo` and collaborator permission | PASS: `push: true`, `admin: true`; collaborator `admin` |
| Remote repository history | GitHub Git references and commits REST endpoints | EMPTY: HTTP 409 `Git Repository is empty.` |
| Existing local commit chain | `git rev-parse HEAD HEAD^` | PASS: `984ab04ab889c8bfae581d47caf5e62c5e7d1e2d` is child of `204196ebb26cf7aa48978d9c3ac9092b69c0cc03` |
| Existing local tree | `git ls-files`, required-doc enumeration, `git fsck --full`, `git diff --check` | PASS: 29 tracked files, 8/8 required root docs, no object/diff errors |
| Existing backend test | `cd backend && python -m pytest -q` | PASS: 1 test in 0.24s |
| Prior verified backup | `zipfile.testzip()` and entry enumeration on `invisible-revenue-foundation-verified.zip` | PASS: valid archive, 96 entries, 8/8 documents |
| Native Git remote reachability | `git ls-remote https://github.com/salma3dnan/invisible-revenue.git HEAD` | BLOCKED: `Could not resolve host: github.com` |
| Exact historical SHA upload | Inspected official GitHub connector write contracts | NOT EXECUTED: no authenticated native push or raw Git commit-object import; reconstructing commits would change SHA |

GitHub write authorization is now present, but no remote commit was created. The earlier reported `push: false` reflects the previous account connection and is superseded. Exact original commit history must be preserved during a future authenticated Git transport operation; no force push, history rewrite, or next-phase implementation is authorized here.



## 2026-12-10 — Resumed foundation verification
Baseline remote reference was read through official GitHub API: `main=0c869f7532fdc9f4dbb394f257ac84af5e1e066d`. Local repository originally clean; prior commits `984ab04` and `204196e` intact. Python 3.13.5, Node 22.16.0, npm 10.9.2; Docker and `psql` missing.

| Verification | Command/method | Result |
|---|---|---|
| Baseline health test | `cd backend && python -m pytest -q` before changes | PASS 1/1 |
| Baseline Alembic | Fresh SQLite `python -m alembic -c alembic.ini upgrade head` then `current` | PASS `b02151f4a9df` |
| Resumed backend tests | `cd backend && python -m pytest -q` | PASS 8/8 including new readiness, model/Decimal/NUMERIC and upgrade-downgrade tests |
| Python syntax | `python -m compileall -q backend/app backend/tests` | PASS |
| YAML parsing | Python `yaml.safe_load` on Compose and CI files | PASS parse; not runtime execution |
| Diff check | `git diff --check` | PASS locally |
| npm install | `npm install --ignore-scripts --no-audit --no-fund --fetch-retries=0 --fetch-timeout=7000` | BLOCKED: DNS EAI_AGAIN for registry.npmjs.org |
| Frontend build/typecheck | `npm run build`, `npx tsc --noEmit` | NOT EXECUTED; package install blocked |
| Real PostgreSQL migration and readiness | Compose/PG server | NOT EXECUTED locally; GitHub Actions configured |
| Docker Compose | `docker compose up --build` | NOT EXECUTED; no Docker binary |
| Playwright screenshots / accessibility | Browser against running Next.js | NOT EXECUTED; no app build |
| Financial engine, auth and org isolation | Real features | NOT IMPLEMENTED / NOT TESTED |

No production verification, financial precision/recall metrics, deployment, licensed photo artifacts or browser screenshot claims. GitHub CI is a new configuration, not an observed pass at time of documentation update. Initial schema/financial rules unchanged.


### Verified GitHub Actions execution — 2026-12-10
**Source:** [GitHub Actions run 48473238475](https://github.com/salma3dnan/invisible-revenue/actions/runs/48473238475), head `f85efc47b6ec2b04ee34fb017bf314d08148f8d5`, status `completed`, conclusion **success** (GitHub REST response).

| CI job | Result | What the workflow executed |
|---|---|---|
| `frontend` | **PASS** | npm install, Next.js production build, TypeScript `tsc --noEmit` |
| `backend` | **PASS** | Python dependency install, pytest, PostgreSQL 16 Alembic `upgrade head`, actual PostgreSQL schema/version and API readiness assertions |

**Important:** CI success verifies only those steps on the published commit. Docker Compose runtime, frontend page in a real browser, screenshots, deployed hosting, and application financial flows remain **not executed / not verified**. Original local npm DNS blocker still exists and is not incorrectly represented as resolved locally.

## Final Phase 2 acceptance evidence — 2026-12-10

### Source, scope and execution environments
- **Remote source before this report:** `main=203259ba80ec1f7b63ae6a527f52da22ab90e150`; original `204196e` ancestor intact. Remote comparison `3a537890…203259ba`: nine additive commits; changed only the acceptance workflow, Compose read-only health proxy configuration, approved-font frontend dependency/layout, browser script, asset register and two genuine screenshots.
- **Local runner:** Debian GNU/Linux 13; Python 3.13.5; Node 22.16.0; npm 10.9.2; Chromium 144.0.7559.96; Docker/psql not installed, native GitHub DNS lookup unavailable.
- **Docker/browser environment:** GitHub Actions Ubuntu 24.04 ephemeral Linux runner, existing Docker Compose services (PostgreSQL 16, Python/FastAPI, Next.js), Playwright Python 1.56.0 Chromium. See [run 48475397783](https://github.com/salma3dnan/invisible-revenue/actions/runs/48475397783): `completed`, conclusion `success`, head `265d380eec114c7d524e60ff63e775f0390bd34b`.
- **Build and unit CI:** [run 48475397754](https://github.com/salma3dnan/invisible-revenue/actions/runs/48475397754): `completed/success` for `backend` and `frontend`, same source commit.

### Evidence table
| Check | Exact command / observation | Outcome |
|---|---|---|
| Local baseline test | `cd backend && python -m pytest -q` | **PASS**, 8 tests in 3.76s |
| Local Python compile | `python -m compileall -q backend/app backend/tests` | **PASS** |
| Local database migration | Set ephemeral SQLite `DATABASE_URL`; `python -m alembic -c alembic.ini upgrade head`, `current`, `downgrade base` | **PASS**, revision `b02151f4a9df` |
| Local API health | FastAPI TestClient `GET /health` | **PASS**, 200 `status=ok` |
| Local readiness failures | TestClient, `DATABASE_URL` absent and invalid driver with secret-like value | **PASS**, safe HTTP 503 with generic message, no credential leak |
| Local readiness success | TestClient with temporary SQLite URL | **PASS**, HTTP 200 `status=ready` |
| Money precision | SQLAlchemy `Contract.amount`, Decimal, PostgreSQL dialect compile | **PASS** through pytest, `NUMERIC(18,2)` |
| Git object/whitespace | `git fsck --full --no-reflogs`, `git diff --check` | **PASS** locally; local checkout is older/dirty, not claimed current |
| Static Docker configuration | Python `yaml.safe_load` on Compose and CI, `docker compose config -q` on hosted runner | **PASS**; db/api/web present |
| Local Docker attempt | `docker compose up --build` | **NOT VERIFIED locally** — `docker: command not found`, exit 127 |
| Hosted Docker build/start | `docker compose up --build -d`, `docker compose ps` | **PASS**, three services running; Docker-enabled Ubuntu 24.04 |
| PostgreSQL schema and Alembic | `docker compose exec -T api python -m alembic -c alembic.ini current`; read-only SQL `SELECT count(*) FROM contracts` | **PASS**, `b02151f4a9df (head)`, table query successful |
| API live health/readiness | `curl --fail http://127.0.0.1:8000/health` and `/health/ready` | **PASS**, 200 responses and expected JSON statuses |
| Browser-origin backend connectivity | `curl --fail http://127.0.0.1:3000/api/health` and `/api/ready`; Playwright `fetch('/api/health')` | **PASS** for only the foundation read-only health proxy; business data APIs not implemented |
| Frontend HTTP | `curl --fail http://127.0.0.1:3000/` | **PASS**, Next.js serves foundation shell |
| Browser visual and basic a11y | `python docs/testing/phase2_browser_acceptance.py` | **PASS** at desktop 1440×900/mobile 390×844; no console/page errors, overflow; landmarks, named link, correct colors, loaded Newsreader and IBM Plex Sans |
| Real PNG screenshots | Playwright `page.screenshot(full_page=True)`, PNG signature/dimensions validated, GitHub screenshot commit `203259b` | **PASS**: desktop `docs/design/screenshots/desktop-1440x900.png`, 1440×988, 68,715 bytes; mobile `docs/design/screenshots/mobile-390x844.png`, 390×915, 44,648 bytes |
| Stop/restart | `docker compose down`; `docker compose up -d`; retry GET web and API readiness | **PASS**, healthy after restart with existing database volume |
| Disposable teardown | `docker compose down --volumes --remove-orphans` in CI finally block | **PASS**, no persistent hosted resources left |
| Frontend production build | GitHub CI `npm install --no-audit --no-fund`, `npm run build`, `npx tsc --noEmit` | **PASS** both on source `265d380eec…`; local install NOT VERIFIED (`ENOTCACHED`) |
| Backend PostgreSQL CI | GitHub CI `python -m pytest -q`; `python -m alembic -c alembic.ini upgrade head`; Python SQL relation/version/readiness checks | **PASS**, eight tests and real PostgreSQL |
| Remote history + file integrity | GitHub Git ref, commit ancestry, Git tree, compare; original commit `204196e` preserved | **PASS**, no force push/rebase |
| Local workspace synchronization | `git remote add origin https://github.com/salma3dnan/invisible-revenue.git`; `git fetch --no-tags origin main` | **BLOCKED** by GitHub DNS. Local dirty checkout preserved; remote remains source-of-truth |

### Security and quality notes
- Current `.gitignore` excludes `.env`, build directories, `node_modules`, `.next`, Python caches. Remote tracked paths and local secret-pattern scan found no real secret files, private keys or token-looking values. This is pattern-based rather than a complete audit; the Docker runner uses an ignored `.env` copied from an example.
- **Examples remain:** `.env.example` and the existing CI workflow contain disposable-only demonstration credentials; one earlier CI log included that CI-only demonstration password. They must not be mistaken for production credentials or reused in an external deployment. Actual credentials were not identified in this review.
- Health-only same-origin proxy is restricted to `http://api:8000` and explicitly exposes only health/readiness routes; no permissive CORS middleware or business API endpoints were added. Authentication and organization-level isolation are not implemented.
- CI shows non-blocking dependency/deprecation warnings (including Node 20 action runtime migration); packages beyond the two approved font versions are not lockfile-pinned. Security dependency scanning, full WCAG audits, deploy staging, and advanced navigation tests remain outside this acceptance scope.
- Earlier acceptance-run failures were **test-harness errors** (SQL quoting and unsupported Playwright browser install on Ubuntu 26.04), corrected with a real PostgreSQL query and pinned Ubuntu 24.04; the successful final run is the authoritative acceptance record. No screenshot is synthetic, AI-generated or a prototype mock.
- **Acceptance conclusion:** Scoped Phase 2 engineering checks **PASS**. Senior architect sign-off is still required before any Phase 3 work. Local Docker/browser test gaps remain local-environment limitations despite hosted acceptance passes.

### Reproduce in a Docker-capable checkout
Safely review and preserve uncommitted local work before updating `main`; do not use reset, force push, or overwrite local changes. After a clean, fast-forward-updated checkout:
```sh
cp .env.example .env
# Replace *both* example password occurrences in the ignored .env file for this local environment.
docker compose config -q
docker compose up --build -d
docker compose ps
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/health/ready
curl -fsS http://127.0.0.1:3000/
curl -fsS http://127.0.0.1:3000/api/health
docker compose exec -T api python -m alembic -c alembic.ini current
docker compose down
docker compose up -d
# Re-check endpoints; docker compose down keeps the local database volume.
```
The pinned Ubuntu 24.04 GitHub acceptance workflow is the canonical reproducible automated browser test. An application production preview, full finance flows, authentication and multi-tenant data security are **not** implied by this infrastructure acceptance.

## Phase 3 regression correction
Prior backend run 48478011886 reported 10 passed, 1 failed (shared metadata table count); frontend passed, per architect review. Corrected scope of foundation model test without changing Decimal or uniqueness assertions. Exact migration table sets checked at foundation and head. New CI results pending; no acceptance claimed.

## Phase 3 ingestion checkpoint

- Baseline `a9573d4`: GitHub runs [48479295696](https://github.com/salma3dnan/invisible-revenue/actions/runs/48479295696)
  and [48479295708](https://github.com/salma3dnan/invisible-revenue/actions/runs/48479295708)
  completed successfully.
- Local Python 3.12 targeted pytest: 6 passed, including XLSX mapping,
  row-number attribution, rollback, dry-run isolation and rejected-file
  repeat handling on SQLite.
- PostgreSQL and Docker/browser checks for this checkpoint were pending
  when the checkpoint was prepared for publication.

## Phase 3 fixture and registry ownership checkpoint

- Published ingestion checkpoint `0d107e0`: [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48480539941)
  and [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48480540038)
  both completed successfully.
- PostgreSQL 16 upgrade to `c31a0f1d0002` passed on a disposable local
  database. The targeted registry test passed and rejected both
  foreign-owner inserts and cross-organization source transfers.
- The full expanded fixture reconciliation was in progress at checkpoint
  preparation. Final results must be recorded after execution.
- GitHub's branch metadata reported `main` as unprotected. Its SHA
  remained `f20df5c2fefec517693ecc83ec72537b6a83dada`.

## Full synthetic controls measured on PostgreSQL 16

Executed on migration `c31a0f1d0002` with Python 3.12. The full backend
suite passed **19 tests**. The source was generated twice, compared
byte-for-byte, imported through preview and transactional persistence,
rejected on repeated submission as a duplicate, and independently
summed from CSV using Decimal. Values below matched the stored counts
and sums. Invoice line sums matched each invoice and allocations matched
each payment less the seeded unallocated MYR 75.00 where applicable.

| Source relation | Stored records | Stored total (MYR) | Source SHA-256 |
| --- | ---: | ---: | --- |
| billing_schedules | 9000 | 50508942.48 | `65f7ec446f861d451d20475c767d8545774f372d938396f3c0bc64975f7be34e` |
| contract_amendments | 15 | 65041.35 | `e165057979b65d052d2fec48b42bf8627d8fdde72aae7b18728b5c391ac55c9e` |
| contracts | 750 | 50510442.48 | `8bf97423dc222c5979bdb2ff1c305209d1d10a20476a2e656a22c7fb054e334e` |
| credit_notes | 15 | 1500.00 | `5223f45f8c38733f99097164a89daafb6a70d47f59fdad32233da11e48b05bd3` |
| customers | 400 | — | `0da3e3a9061b7015a9d8eacddf298c261293c8a5e1df02e4f1240961dc2dc580` |
| discount_approvals | 15 | 1500.00 | `20aab7726cf03b3cc93f1aa9cf4be6e307c9d00c0c6b51dae979ad4f697c0a37` |
| invoice_lines | 8970 | 50304818.43 | `73e892d0567d58588dab02bff8fd9a1169269f3615e1e69c59ef2f0a5e7b6eda` |
| invoices | 8970 | 50304818.43 | `9f264827510b54b8e5558040d8e633a62f335e3bbb12d686231853893dd06651` |
| payment_allocations | 8970 | 50301818.43 | `29ed127ea009c19fb39c7f11eacdfcaeee57a5612dba764c688289458283e8d9` |
| payments | 8970 | 50302943.43 | `7695ec235391f9d8465872703726b1d294c1c95d127e473aefae13755daf00f6` |
| service_deliveries | 9000 | 50508942.48 | `fb3c3a66da6bb12691f868c870b31a13efb58073a6d5117adcad1494e2069a25` |

Independent ground-truth manifest contained 165 entries with SHA-256
`a4ca5ab9c2b0ebb1d85911d6431c230a00349e06d2cc404cca1b4381da6a9283`.
The MYR 1,125.00 difference between receipts and allocations is the
unallocated balance. The MYR 3,000.00 difference between invoices and
allocations reflects approved credits and outstanding installments in
these fixtures.

[Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48481013031)
and [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48481013038)
for `387fb51` both completed successfully.

### Contract ownership checkpoint

- PostgreSQL 16 upgrade to `c31a0f1d0003`, downgrade to the foundation,
  and re-upgrade passed on a disposable database.
- PostgreSQL test for same contract reference across tenants and
  rejection of an attempted cross-tenant customer link passed.
- SQLite migration round trip with a pre-existing foundation contract
  passed and verified its backfilled organization.
- The full rerun on `c31a0f1d0003` and its hosted CI were pending at
  checkpoint preparation.

## Offline credential and lineage checkpoint

- Contract ownership checkpoint `13f7ad6`: 20 backend tests passed
  with PostgreSQL 16. Stored counts, SHA-256 digests and MYR controls
  matched the preceding fixture verification. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48481348244)
  passed. [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48481348266)
  were pending at checkpoint preparation.
- Migration `c31a0f1d0004` applied successfully on PostgreSQL 16. The
  targeted PostgreSQL and SQLite tests passed (2 tests). Anonymous,
  wrong-tenant, expired and revoked credentials were rejected, and the
  test verified tenant-scoped keyset pages and persisted row lineage.
- Full PostgreSQL/backend rerun and hosted CI for this checkpoint were
  pending when prepared for publication.

## Normalized exception source checkpoint

- Offline credential and lineage checkpoint `7c3ea03`: 21 backend
  tests passed with PostgreSQL 16 and the stored controls matched
  the previous fixture. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48481653294)
  passed.
- Migration `c31a0f1d0005` applied on PostgreSQL 16. Executed the
  small three-contract load and independently matched all 11 anomaly
  and legitimate-case records to the separate manifest.
- SQLite migration, import and source parsing tests passed (10), including
  persistence of multiple parser errors without financial records.
- Full dataset and hosted checks for the new migration were in progress.

## Full fixture evidence and managed demo checkpoint

On `c31a0f1d0005`, the Python 3.12/PostgreSQL 16 backend suite passed
21 tests. The full-size run independently reconciled 165 manifest
entries (15 each for four anomaly families and seven legitimate
scenarios), 9,000 billing terms, 15 service cancellations, 30 invoice
discounts and 15 approved payment arrangements. The new discount
and arrangement source controls were MYR 3,000.00 and MYR 1,500.00,
respectively. The 400 customers, 750 contracts, 9,000 deliveries and
8,970 rows each for invoices, lines, payments and allocations matched
their source counts, as did all monetary controls.

On `c31a0f1d0006`, the targeted SQLite migration test and PostgreSQL
demo workflow passed (2 tests). The workflow covered creation, initial
seed, idempotent seed, rejection of a reset against an ordinary
organization, reset of a managed demo, and reseed.

## Expanded fixture controls on PostgreSQL 16

Independent reconciliation on `c31a0f1d0005` verified all 165 manifest
entries, deterministic source bytes and the following source and
database totals. The manifest SHA-256 was
`a4ca5ab9c2b0ebb1d85911d6431c230a00349e06d2cc404cca1b4381da6a9283`.

| Source relation | Stored records | Stored total (MYR) | SHA-256 |
| --- | ---: | ---: | --- |
| billing_schedules | 9000 | 50508942.48 | `a6f27abc33d87034454efa977b353a99fe16f502c87864e27f25e5899f4a4b60` |
| billing_terms | 9000 | — | `0eb4e33e7e1a8c5bd63fd446a00c589030077f9ce47949ce1007b10936c499c8` |
| contract_amendments | 15 | 65041.35 | `e165057979b65d052d2fec48b42bf8627d8fdde72aae7b18728b5c391ac55c9e` |
| contracts | 750 | 50510442.48 | `8bf97423dc222c5979bdb2ff1c305209d1d10a20476a2e656a22c7fb054e334e` |
| credit_notes | 15 | 1500.00 | `5223f45f8c38733f99097164a89daafb6a70d47f59fdad32233da11e48b05bd3` |
| customers | 400 | — | `0da3e3a9061b7015a9d8eacddf298c261293c8a5e1df02e4f1240961dc2dc580` |
| discount_approvals | 15 | 1500.00 | `20aab7726cf03b3cc93f1aa9cf4be6e307c9d00c0c6b51dae979ad4f697c0a37` |
| invoice_discounts | 30 | 3000.00 | `d06b5f14c7bf6633b8a9e81ef33aaf7b149daafecda17d8cac6653a449060099` |
| invoice_lines | 8970 | 50304818.43 | `2c3739f567915ea9c99d230b879538f6e2d32db35abb69e0cbb31f478bfb0806` |
| invoices | 8970 | 50304818.43 | `889cb2e4bf97700b088d1488078a8ce280f6a98dc36283dc2677f8ce1b69b3d6` |
| payment_allocations | 8970 | 50301818.43 | `29ed127ea009c19fb39c7f11eacdfcaeee57a5612dba764c688289458283e8d9` |
| payment_arrangements | 15 | 1500.00 | `2b7e1755f29f62ed8685ad29d4e0ed0dd09aa0eedbd5af236e479a718b435f2a` |
| payments | 8970 | 50302943.43 | `0d9a2ca7d0e60a24692e419b912217bb50321c8bb92f19b20df522e1b89463ab` |
| service_cancellations | 15 | — | `27955c0ebc74f5c6fa4be5b134cf3ec980c01b0d20e4b1bc6be41abe2eedfa18` |
| service_deliveries | 9000 | 50508942.48 | `fb3c3a66da6bb12691f868c870b31a13efb58073a6d5117adcad1494e2069a25` |

### Directory, audit and quality checkpoint

- PostgreSQL upgrade, downgrade to the foundation and re-upgrade with
  `c31a0f1d0007` succeeded.
- 24 local backend tests passed with PostgreSQL 16 and one full-dataset
  test deselected for that targeted rerun. Coverage included scoped
  roles and profiles, import audit evidence, scoped data-quality
  controls, demo reset and reseed, and mapped Excel dry-run and import.
- A preliminary quality control test found a SQLAlchemy result
  conversion error. The aggregation now reads the result rows directly
  and the rerun passed.
- On `a751a39`, [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482158295)
  and [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482158258)
  completed successfully. Final full-dataset and hosted verification
  for the directory checkpoint were still in progress.

## Phase 3 verified acceptance evidence

Implementation commit
[`459f43627e6d6d1c7d63868811b4083095b47089`](https://github.com/salma3dnan/invisible-revenue/commit/459f43627e6d6d1c7d63868811b4083095b47089)
includes seven published checkpoints after `a9573d4`. Review the
[complete change set](https://github.com/salma3dnan/invisible-revenue/compare/a9573d4...459f436)
for the 22 implementation and documentation files. The migration chain
is `b02151f4a9df → c31a0f1d0001 → 0002 → 0003 → 0004 → 0005 → 0006 → 0007`.

| Requirement | Result | Executed evidence |
| --- | --- | --- |
| Relational integrity and migration history | Passed | PostgreSQL 16 upgrade, downgrade to the original foundation, and re-upgrade. SQLite verified a backfill on a pre-existing foundation contract. PostgreSQL rejected forged registry, customer, and directory links. Local microchecks verified tenant ownership and MYR 12.34 precision for refunds and renewals. |
| Trusted tenant context | Passed for the offline service | PostgreSQL rejected missing, wrong-tenant, expired and revoked credentials, and a quality report request for a different tenant. Hosted HTTP checks cover health and readiness. |
| Deterministic synthetic data | Passed | Generated identical files twice for a 12-month 2025 MYR dataset. Imported 400 customers, 750 contracts, 9,000 deliveries and 8,970 rows each for invoices, lines, receipts and allocations. The controls table above also lists the supplemental sources and SHA-256 checksums, all reproduced in the final CI run. |
| Four anomaly families | Passed | Independent PostgreSQL queries agreed with the manifest for 15 overdue unbilled deliveries, 15 underbilled schedules, 15 unauthorized discounts and 15 receipts with unallocated balances. |
| Legitimate exception cases | Passed | Reconciled 15 each for billing grace, approved discounts, amendments, split milestone billing, credit notes, approved cancellations and payment arrangements. |
| Ingestion, lineage and data quality | Passed | Mapped CSV/XLSX, Excel dry run, idempotent repeat, concurrent upload lock, rollback, row error retention, import audit and paginated history all exercised. The seed CLI created, seeded, reset and re-seeded an explicitly marked three-contract demo. The quality control report matched its MYR 75.00 unallocated amount. |
| PostgreSQL monetary integrity | Passed | Invoice and line controls both MYR 50,304,818.43. Receipts MYR 50,302,943.43 and allocations MYR 50,301,818.43. The MYR 1,125.00 unallocated balance represents received cash. |
| Backend and PostgreSQL CI | Passed | 17 standard tests passed and 8 PostgreSQL tests were skipped in the initial step. All 8 passed in the dedicated PostgreSQL 16 step. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482806584) |
| Frontend build and typecheck | Passed | Next.js production build and TypeScript checks passed in the same Foundation workflow. |
| Docker and browser regressions | Passed | Live API, PostgreSQL, frontend, desktop and mobile Chromium, screenshots, volume-preserving restart and cleanup passed. [Compose and browser run](https://github.com/salma3dnan/invisible-revenue/actions/runs/48482806609) |
| Repository persistence | Passed | GitHub verified the Phase 3 ref, original ancestor, and matching published tree. The local workspace's first-party GitHub CLI identity lacked push permission, so publication used the official GitHub connector for the repository owner. |
| Main protection and phase approval | Open | The `main` SHA remains at the accepted baseline. GitHub reported no effective protection. Architect acceptance remains pending. |

The final runs tested the implementation commit cited above. This
documentation-only handover records those results. No production
deployment or performance/load capacity assessment was executed.

## Phase 4 billing rules checkpoint

Three targeted rule tests passed. They cover the inclusive end of the
billing grace period, approved cancellations, amended and partially
billed obligations, approved credits and discounts, overlap, and exact
cent attribution. No dataset performance claim was made at this checkpoint.

## Phase 4 payment reconciliation and evidence checkpoint

- Seven rule tests and the SQLite migration round trip passed.
- PostgreSQL upgraded from base to `d41a0f1d0001`. The targeted
  persistence integration passed concurrent request deduplication,
  stable finding identities, evidence retrieval, result isolation and
  rejection of a direct cross-organization observation foreign key.
- Hosted and local full fixture evaluation were in progress when this
  checkpoint was prepared.

## Phase 4 rule review checkpoint

Targeted tests covered detection history, the historical grace-period
cutoff, protected demo reset, invoice lines dated before issuance, and
single-use discounts. A separate refund edge case keeps approved but
unpaid refunds out of the cash calculation. The published rule version
will be used for the final independent fixture comparison.

The targeted PostgreSQL and pure-rule rerun for the reviewed behavior
passed 13 tests with the full-manifest case deselected in that command.
The earlier full fixture run matched all 60 anomaly identities and
amounts and left all 105 legitimate cases clear. Final hosted
verification will rerun that comparison on version `1.0.1`.

## Phase 4 portable fingerprint verification

Version `1.0.1` passed GitHub [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48487918796)
and [Compose/browser acceptance](https://github.com/salma3dnan/invisible-revenue/actions/runs/48487918858).
All 60 anomaly identities and amounts matched and all 105 legitimate
cases remained clear. The local and hosted source digests differed
because the snapshot included database-local organization IDs.
Version `1.0.2` excludes those IDs from the source digest and includes
them explicitly in each run key. Fourteen targeted local tests passed,
including identical source fingerprints with separate tenant run IDs
and rejection of cross-tenant lookup.

## Phase 4 acceptance report

### Verified dataset and financial results

Implementation
[`665c23d26ac82e3cba7e2c7e42dd748ea962a7e3`](https://github.com/salma3dnan/invisible-revenue/commit/665c23d26ac82e3cba7e2c7e42dd748ea962a7e3)
runs rule version `1.0.2`. The detector evaluated the original
400-customer, 750-contract Phase 3 dataset in PostgreSQL 16 through
December 31, 2025. The evaluation opened the unchanged manifest only
after detection. Its SHA-256 was
`a4ca5ab9c2b0ebb1d85911d6431c230a00349e06d2cc404cca1b4381da6a9283`.

| Module | True positives | False positives | False negatives | Precision | Recall | Detected variance (MYR) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| A — Unbilled services | 15 | 0 | 0 | 100% | 100% | 66,541.35 |
| B — Contract underbilling | 15 | 0 | 0 | 100% | 100% | 1,500.00 |
| C — Unauthorized discounts | 15 | 0 | 0 | 100% | 100% | 1,500.00 |
| D — Payment reconciliation | 15 | 0 | 0 | 100% | 100% | 1,125.00 |

The comparison matched finding identities and exact amounts. All 105
legitimate examples remained clear. The 60 matched anomalies included
45 findings totaling **MYR 69,541.35 of suspected revenue exposure** and
15 unallocated receipt balances totaling **MYR 1,125.00 of cash**.
Invoice receivables totaled MYR 1,500.00, all covered by documented
payment arrangements. Verified recovery was MYR 0.00. These are staged
synthetic results. The manifest tests unallocated balances for rule D.
Independent cases cover potential duplicates, partial payments,
overpayments, incorrect allocations and settled refunds.

### Evidence examples

The PostgreSQL small-fixture smoke run used the same seed as the
full fixture. Saved evidence included source table, file, row number,
reference, date and SHA-256 plus the following calculations.

| Rule and subject | Observed calculation | Evidence |
| --- | --- | --- |
| A, `K0000-03` | MYR 2,249.06 completed and expected. MYR 0.00 invoiced after March 22, 2025. | Billing schedule, agreed terms and completed service. |
| B, `K0000-04` | Expected MYR 2,249.06 less MYR 2,149.06 billed leaves MYR 100.00. | Billing schedule, terms, invoice and line. |
| C, `K0000-05` | MYR 100.00 applied and MYR 0.00 authorized. | Applied discount, invoice and line with recorded policy and approval inputs. |
| D, `K0000-08` | MYR 2,324.06 received less MYR 2,249.06 allocated leaves MYR 75.00 of unallocated cash. | Receipt and payment allocation. Exposure on this finding is zero. |

### Acceptance matrix

| Requirement | Result | Evidence |
| --- | --- | --- |
| Four financial modules and configurable rules | Passed | Rules A–D run through the authorized offline CLI and service. Reporting date, grace settings, percentage discount limit and minimum variance are part of each reproducible run. |
| Financial precision and exposure deduplication | Passed | Decimal calculations, NUMERIC observations and cent-conserving proportional allocation. In the overlap test, MYR 30.00 of total difference was split into MYR 10.00 underbilling plus MYR 20.00 discount exposure. Duplicate and overpayment controls contributed zero exposure. |
| Evidence and investigation status | Passed | Stored tenant finding ID, rule version, status, timestamp, inputs, calculation, classification, review action and source lineage. Local CLI execution and later retrieval returned identical observations. |
| Idempotency and tenant isolation | Passed | Concurrent identical operations returned one persisted run. Changes to parameters preserved prior observations and reused finding IDs. Equivalent source snapshots produced equal digests but separate tenant run IDs. Credential and composite-key tests rejected cross-organization access. |
| Historical source and schema protection | Passed | Earlier migrations and the original fixture generator were preserved. Rolling back only Phase 4 locally removed detection tables while all 34 small-fixture invoice rows remained. Upgrade reapplied cleanly. |
| Full PostgreSQL evaluation | Passed | 60 true positives, zero false positives and negatives. Local and GitHub PostgreSQL produced the same source digest `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`. |
| Backend, PostgreSQL and frontend CI | Passed | [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48488377508) passed 28 standard tests and 12 dedicated PostgreSQL tests. The 12 PostgreSQL tests were intentionally skipped in the standard step. Migration upgrade, foundation downgrade, re-upgrade, FastAPI readiness, Next.js build and TypeScript passed. |
| Docker and browser | Passed | [Compose/browser run](https://github.com/salma3dnan/invisible-revenue/actions/runs/48488377505) passed with live PostgreSQL, API readiness, desktop and mobile Chromium, real screenshot artifact, volume-preserving restart and teardown. |
| GitHub persistence and recovery | Passed | Phase 4 was created from `82c76e8`. All four code checkpoints were published to the requested branch. The Phase 3 recovery ref and `main` were verified at their prior SHAs. |
| Phase gate | Open | Senior architect approval is required before Phase 5. |

The source model lacks unique bank transaction identifiers, tax
breakdowns, historically versioned discount policy, and a direct
delivery-to-invoice-line relationship. Possible duplicates require
corroboration. Approved arrangements keep their amounts in receivables
and outside Phase 4 partial-payment findings. Production calibration,
financial HTTP access and the full dossier UI were outside these checks.

## Phase 5 showcase checkpoint

The browser suite exercises the showcase at 1440, 1280, 768 and 390 CSS
pixels. It checks the focus path, dialogs, filters, sorting, validation,
semantic financial labels and palette contrast. It captures desktop and
mobile screenshots. Final execution results follow separately.

### Phase 5 contrast and responsive correction

The first local browser run found 4.04:1 contrast for stone on beige.
Sidebar captions now use ink on beige, measured at 11.20:1. The next
Chromium run passed all four viewport checks. The small-screen register
was then refined to keep amounts visible alongside finding titles.
The final browser run verifies this layout.

## Phase 5 acceptance matrix

Tested implementation `e6ff788c18bb972d497e002f2d59a8f0fb5dabf0` on
`phase5-design-system`. The reference route is `/design-system`.

| Requirement | Outcome |
| --- | --- |
| Visual tokens and identity | Passed. The existing six brand colors and Newsreader / IBM Plex font roles are used with reusable type, spacing, border, surface, elevation, interaction and layout tokens. |
| Reusable application components | Passed. Shell and section navigation, page header and breadcrumbs, buttons and disclosure actions, labeled search and selection inputs, numeric table and sorting, metrics, indicators, card, evidence metadata, empty/loading/error states, inline validation, modal, drawer and responsive grids are implemented. |
| Financial presentation | Passed. Five separate textual financial classifications with right-aligned MYR in the register. Demonstration records are identified as synthetic throughout the showcase. |
| Responsive behavior | Passed in local production Chromium at 1440, 1280, 768 and 390 CSS pixels. No horizontal page overflow. The phone view retained visible numeric amounts. |
| Accessibility checks | Passed targeted keyboard and browser checks for the skip link, visible focus, focus return, Escape dismissal, accessible names, input error association, filtering, sorting and dialog semantics. Tested normal text color pairs measured at least 4.96:1. Stone on beige originally measured 4.04:1. Sidebar captions now use ink on beige at 11.20:1. |
| Screenshots | Passed. Genuine local production-build Chromium captures at [desktop 1440×900](docs/design/screenshots/phase5-showcase-1440x900.png) and [mobile 390×844](docs/design/screenshots/phase5-showcase-390x844.png). The files are full-page captures. |
| Frontend build and type checking | Passed locally with Next.js production build and TypeScript. The showcase is statically generated. |
| Backend and PostgreSQL | Passed. GitHub ran 28 standard tests, with 12 PostgreSQL-only tests skipped in that step and all 12 passed in the dedicated PostgreSQL step. The 60 expected findings, accepted source fingerprint and monetary controls matched Phase 4. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48490383982) |
| Hosted frontend, Docker and browser | Passed. Next.js production build, TypeScript, live Compose services, desktop/mobile foundation regressions, four-width showcase checks, volume-preserving restart and teardown. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48490383982) · [Compose/browser checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48490383981) |
| Preservation and security | Passed. Git diff showed no backend changes. The showcase uses bundled synthetic examples and makes no financial network requests. |
| Branch preservation | Passed. Published work on the branch created from the accepted Phase 4 handover. Main, Phase 3 and Phase 4 refs retained their accepted SHAs. |
| Phase gate | Open. Phase 6 requires explicit architect acceptance. |

The showcase is a component reference. Application integration, screen
reader testing and a comprehensive WCAG conformance audit are outside
the completed checks.

## Phase 6 implementation checkpoint

The targeted identity and migration suite passed nine cases on SQLite
and PostgreSQL. It covers anonymous denial, invalid credentials, HTTPS
cookie flags, expiration, logout replay, cross-tenant access, rejection
of injected roles, origin enforcement and concurrent onboarding. The
local Next.js production build and TypeScript passed. Hosted regression
and browser verification are in progress.

### Phase 6 browser checkpoint correction

The first Compose run reached the identity flow but the invalid sign-in
assertion selected both the inline validation message and Next.js's
route announcer. The test now scopes errors to the form, waits for the
registration route before filling fields and uses keyboard modality
for the visible focus check. The Chromium flow then passed against
the local production build at 1440, 768 and 390 CSS pixels. A subsequent
hosted replay timed out during sign-in after logout. The account actions
now wait for hydration, and acceptance verifies the authentication
responses before asserting navigation. The final local and hosted
browser runs passed all three viewports.

## Phase 6 acceptance matrix

Tested implementation
[`0fefdbd7a1aa2e15f528741c1a0be398a27520b6`](https://github.com/salma3dnan/invisible-revenue/commit/0fefdbd7a1aa2e15f528741c1a0be398a27520b6).

| Requirement | Result and evidence |
| --- | --- |
| Public landing page | Passed. Presents the revenue assurance problem, four investigation categories, documentary method, planned dossier and synthetic demo disclosure. Workspace navigation invokes the real session boundary. |
| Interactive authentication | Passed. FastAPI verifies salted scrypt passwords and opaque, digest-backed sessions. Tests exercise invalid credentials, lockout, expiry, logout replay, cookie flags and cache controls. |
| Onboarding | Passed. A registered account creates a durable organization and owner membership in one transaction. Concurrent setup produces one organization. Validation and existing-membership errors are visible. |
| Protected workspace | Passed. Next.js verifies each authenticated page request and routes signed-out users to sign-in and new users to onboarding. The workspace displays stored organization context and an account menu with real sign-out. Deferred workflow names are labeled unavailable. |
| Tenant security and integration | Passed. Authentication denial, cross-tenant organization access, injected membership/role rejection, exact-Origin JSON mutation checks and logout invalidation were exercised over the HTTP contract. The proxy only maps identity and health routes. |
| Responsive and accessibility | Passed targeted Chromium checks at 1440, 768 and 390 CSS pixels. Coverage includes visible keyboard focus, form labels and errors, semantic headings, responsive overflow and the complete account lifecycle. A full WCAG and assistive-technology audit remains future work. |
| Genuine screenshots | Passed. Local production Chromium captures show the landing, login, onboarding and authenticated workspace with disposable demo account data. Captures are stored under `docs/design/screenshots/phase6-*`. |
| Backend, frontend and migration regressions | Passed. CI recorded 33 standard and 17 PostgreSQL tests passed, plus the Next.js production build, TypeScript, database readiness and the Alembic upgrade/downgrade cycle. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48493657946) |
| Financial controls | Passed. The 60 expected findings, 105 legitimate cases, accepted source fingerprint and MYR controls matched Phase 4. Suspected exposure remained MYR 69,541.35, unallocated cash MYR 1,125.00, outstanding arranged receivables MYR 1,500.00 and verified recovery MYR 0.00. |
| Hosted Compose and browser | Passed. Public, showcase and authenticated flows passed, along with the live PostgreSQL/API checks and volume-preserving restart. [Compose/browser workflow](https://github.com/salma3dnan/invisible-revenue/actions/runs/48493657978) |
| Persistence and boundaries | Passed. Work was published incrementally from the accepted Phase 5 handover. Previous refs, detector logic and fixture generation were preserved. Phase 7 awaits architect approval. |

Security limitations are documented in ARCHITECTURE.md. The landing
uses an editorial evidence index and typography. It includes no
third-party photography or simulated screenshots. The reference
component demo remains synthetic. Financial workflow implementation
belongs to Phase 7.

### Chromium screenshots

| Screen | Desktop | Mobile |
| --- | --- | --- |
| Landing | [1440×900](docs/design/screenshots/phase6-landing-1440x900.png) | [390×844](docs/design/screenshots/phase6-landing-390x844.png) |
| Login | [1440×900](docs/design/screenshots/phase6-login-1440x900.png) | [390×844](docs/design/screenshots/phase6-login-390x844.png) |
| Onboarding | [1440×900](docs/design/screenshots/phase6-onboarding-1440x900.png) | [390×844](docs/design/screenshots/phase6-onboarding-390x844.png) |
| Workspace | [1440×900](docs/design/screenshots/phase6-workspace-1440x900.png) | [390×844](docs/design/screenshots/phase6-workspace-390x844.png) |

The files are full-page captures. The Compose workflow artifact also includes tablet captures.

## Phase 7 API checkpoint

The workspace lifecycle test passed on SQLite and PostgreSQL. It
exercised scoped imports, rejection evidence, detection, findings
pagination and filtering, investigation transitions and notes,
correction invoice and payment evidence, duplicate recovery denial,
case persistence across detection, tenant isolation and owner-only
writes. The SQLite migration round trip also passed.

### Phase 7 integrated workspace checkpoint

The [API Foundation workflow](https://github.com/salma3dnan/invisible-revenue/actions/runs/48552008627)
passed 34 standard tests and 18 PostgreSQL tests. It reproduced the
accepted 60 findings, 105 legitimate cases, source fingerprint and
monetary controls.

The local Next.js production build and TypeScript passed. Chromium
tested financial import, detection, a dossier decision, a corrective
invoice and a MYR 150.00 verified recovery against disposable synthetic
data. Desktop and mobile overview and dossier rendering were exercised.
Phase 6 identity flow regression passed on desktop, tablet and mobile
against the new organization-specific landing route.

Early browser attempts found stale workspace state after client-side
navigation and an ambiguous dialog locator. Financial screens now use
normal navigation and refresh their stored results after successful
mutations. The browser lifecycle then passed.

### Phase 7 confirmation across detection runs

A later run classified a previously confirmed schedule under a
different rule. The lifecycle regression on SQLite and PostgreSQL
verified the finding stays visible, its positive confirmation is
rejected, and the overview excludes the overlapping exposure. The
new migration also upgraded a PostgreSQL database with existing
Phase 7 case and recovery data.

## Phase 7 acceptance matrix

The implementation under review is
[`e89af6e53c083907e6ee16c9c60eeb8718a7b138`](https://github.com/salma3dnan/invisible-revenue/commit/e89af6e53c083907e6ee16c9c60eeb8718a7b138)
on [`phase7-core-application`](https://github.com/salma3dnan/invisible-revenue/tree/phase7-core-application).
The branch starts at the accepted Phase 6 handover
[`9b0b14f1c69f71a40508d049778ae18da59733aa`](https://github.com/salma3dnan/invisible-revenue/commit/9b0b14f1c69f71a40508d049778ae18da59733aa).

| Area | Verification |
| --- | --- |
| Functional architecture | The interactive Next.js workspace calls tenant-scoped FastAPI contracts through a same-origin proxy. The server invokes the existing ingestion and deterministic detection services using its own database transaction. |
| Authenticated API | HTTP lifecycle tests on SQLite and PostgreSQL exercised interactive session authentication, scoped reads, owner mutations, exact-origin checks, bounded pages and private response caching rules. See [ARCHITECTURE.md](ARCHITECTURE.md). |
| Executive overview | Persisted detection runs, case decisions, allocations, import batches and activity drive the dashboard. Confirmed totals link to reviewed observations, including closed cases. The empty organization and first completed run were exercised in Chromium. |
| Findings register | Tested saved observations with module and text filters, run selection, pagination and stable ordering. The API also supports classification, priority and investigation status. |
| Revenue Evidence Dossier | Chromium opened a saved case and displayed its evidence index. The dossier exposes rule version, expected and actual values, calculations, source checksums and row references, related documents, historical observations and current case state. |
| Investigation management | Tests covered validated transitions, a required review decision, evidence assessment, notes, assignment and recorded corrective actions. Append-only activity records identify the authenticated actor and support pagination. |
| Recovery | A received payment allocation on a separate corrective invoice verified MYR 150.00 in a synthetic case. An issued invoice alone left verified recovery at zero. The API rejected duplicate and excessive claims and required payment evidence. |
| Customer and contract records | Chromium opened the customer register. API lifecycle tests traversed related contract, customer and service records. Scoped record endpoints also expose renewals, amendments, discounts, invoices, payments, credits and cases. |
| Imports | The accepted CSV and Excel pipeline provides mapping, dry-run, confirmation, batch history, reconciliation controls and row-level rejection evidence. The interactive workflow exercised mapped CSV and duplicate prevention. The existing ingestion suite covers Excel. |
| Detection execution | An owner ran the approved engine with the reporting date and configuration controls. The resulting run stores its status, parameters, rule set, completion time, source fingerprint and summary. Repeating identical parameters reused the run. A forced interruption rolled back partial results and recorded an auditable failed attempt on SQLite and PostgreSQL. |
| Finance and re-detection | The PostgreSQL evaluator matched the accepted fixture. Re-detection preserved a closed case, immutable observations and verified recovery. The cross-run test rejected a later rule claiming a billing schedule already confirmed by another case. |
| Tenant and role isolation | Anonymous requests received 401, foreign organization and run references received 404, and a member could read while owner-only writes returned 403. Prior session, logout and protection flows passed in Chromium. |
| Database migrations | Phase 7 adds `a71a0f1d0001` for review, actions, recovery and audit, `a71a0f1d0002` for confirmation scope, and `a71a0f1d0003` for detection status. Upgrade, downgrade and re-upgrade were exercised on SQLite and PostgreSQL. |
| Backend and PostgreSQL | 34 tests passed in the standard backend suite and 18 passed in the PostgreSQL suite. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48558372205) |
| Frontend and browser | Next.js production build and TypeScript passed. Hosted Compose covered the Phase 2, 5, 6 and 7 journeys, checked PostgreSQL readiness and preserved data across a restart. Phase 7 covered the full workflow with desktop and mobile checks, keyboard focus and form labels. [Compose/browser workflow](https://github.com/salma3dnan/invisible-revenue/actions/runs/48558372229) |
| Screenshots | The capture table below contains full-page Chromium images from the real application with a disposable synthetic organization. The hosted workflow also archives browser output. |
| Limitations | Recovery depends on imported settlement evidence. The source model has no unique bank transaction identifiers or historically versioned discount policies. Post-verification refunds and reversals require reconciliation. The browser test covers accessibility basics. |
| Handover and preservation | The implementation and handover were published on the Phase 7 branch. GitHub refs for `main` and Phases 3–6 match the accepted pre-Phase 7 values. Project status, architecture, finance rules and setup instructions are updated. Phase 8 awaits senior architect acceptance. |

### Accepted financial regression controls

| Control | Reproduced value |
| --- | --- |
| Seeded anomalies | 60 of 60 |
| Legitimate control examples | 105 |
| Source SHA-256 | `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8` |
| Suspected exposure | MYR 69,541.35 |
| Unallocated cash | MYR 1,125.00 |
| Outstanding arranged receivables | MYR 1,500.00 |
| Verified recovery on the accepted fixture | MYR 0.00 |

The MYR 150.00 settlement in the application test comes from a separate
disposable organization with an imported corrective invoice, receipt and
payment allocation.

### Preserved GitHub branches

| Branch | Verified SHA |
| --- | --- |
| `main` | `f20df5c2fefec517693ecc83ec72537b6a83dada` |
| `phase3-data-engineering` | `82c76e85fe97cc9fec526bdffa8d067a1b297c23` |
| `phase4-detection-engine` | `fa3b94d13de7f566f88e45cfc441f635eaf34c20` |
| `phase5-design-system` | `e2f81a3a9ec7dc0bc436db69363a7083e5ca40f0` |
| `phase6-frontend-foundation` | `9b0b14f1c69f71a40508d049778ae18da59733aa` |

### Phase 7 Chromium screenshots

| Application screen | Desktop | Mobile |
| --- | --- | --- |
| Executive overview | [1440 px](docs/design/screenshots/phase7-overview-desktop.png) | [390 px](docs/design/screenshots/phase7-overview-mobile.png) |
| Findings register | [1440 px](docs/design/screenshots/phase7-findings-desktop.png) | |
| Revenue Evidence Dossier | [1440 px](docs/design/screenshots/phase7-dossier-desktop.png) | [390 px](docs/design/screenshots/phase7-dossier-mobile.png) |
| Recovery | [1440 px](docs/design/screenshots/phase7-recovery-desktop.png) | |
| Financial records | [1440 px](docs/design/screenshots/phase7-records-desktop.png) | |
| Imports | [1440 px](docs/design/screenshots/phase7-imports-desktop.png) | |
| Detection rules | [1440 px](docs/design/screenshots/phase7-detection-desktop.png) | |

## Phase 8 snapshot checkpoint

The workspace lifecycle passed on SQLite and PostgreSQL. A saved report
stayed unchanged after later decisions and settlement. A newly captured
historical report reproduced the original totals. The test also covered
current recovery totals, run comparison, pagination and tenant denial.

### Phase 8 reports, exports and recovery checkpoint

The SQLite and PostgreSQL lifecycle verified CSV totals against
saved report totals, PDF generation for all four document types,
repeated exports, cross-tenant denial and export audit evidence.
A pending refund remained unresolved. A posted MYR 40.00 refund
reduced current verified recovery from MYR 150.00 to MYR 110.00.
Repeating reconciliation made no duplicate adjustment. The
previously saved report still shows MYR 150.00 in verified recovery.
Spreadsheet formula protection passed eight focused checks.

A follow-up hardening check covers identical repeated PDF output,
concurrent reconciliation of one receipt, a source-marked void,
invalid report scope, output row limits and a sanitized database
failure. Chromium independently downloaded an executive PDF and
findings CSV and found the two export events at 1440, 768 and 390
CSS pixels. The executive PDF rendered on two A4 pages. Its printed
date, fingerprint and MYR 150.00 matched the saved synthetic report.

## Phase 8 acceptance matrix

The [tested implementation](https://github.com/salma3dnan/invisible-revenue/commit/6ff1e615ebf63ab37adae9d1219af58e113f03ff)
is on `phase8-reporting-reliability` and descends from the accepted
Phase 7 handover `5c889b2d60b0284f55035c977eda66320937c264`.

| Area | Evidence |
| --- | --- |
| Financial reports | Saved reports show separately calculated suspected and confirmed exposure, verified recovery, outstanding receivables, unallocated cash, payment exceptions, and the remaining recoverable amount. Findings include source provenance, exposure included in the report, aging and status. The reports also show comparisons, department exposure and import freshness. |
| Historical snapshot | A report saved before confirmation and recovery returned identical JSON after later changes. A new report scoped to the original run reproduced its totals. A previously saved recovery report retained the original verified figure after an adjustment. |
| CSV correctness | CSV used saved records, stable ordering, report context, finding identifiers and source checksums. The exported amounts summed to the report's suspected exposure. Formula prefixes, whitespace and controls were tested. |
| PDF reports | Executive, findings, dossier and recovery documents generated from persisted reports. The executive PDF downloaded in Chromium, extracted with its correct figures and SHA-256, and rendered as two inspected A4 pages with page headings and footers. |
| Audits and permissions | Both browser downloads created actor-attributed audit entries. Anonymous reports were denied, foreign-tenant report IDs and exports returned 404, and organization-level authorization tests remained in place. |
| Recovery adjustments | A pending refund remained unresolved. A posted MYR 40.00 refund reduced a synthetic verified settlement to MYR 110.00. Concurrent retries wrote one adjustment. A source-marked allocation void reduced the remaining settlement to zero in the API test. |
| Reliability | Tests covered bounded API pages, a rejected oversized historical projection, invalid reporting scope, deterministic repeated export bytes, and a sanitized 503 after an injected database failure. Report creation and adjustment are serialized by organization. |
| Migrations | `a81a0f1d0001` stores report snapshots and `a81a0f1d0002` stores append-only settlement adjustments. Local SQLite and PostgreSQL upgraded, rolled back to the original foundation, and upgraded again. |
| Backend, PostgreSQL and frontend | 42 standard backend tests and 18 PostgreSQL tests passed. Next.js production build and TypeScript passed. [Hosted Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48563671805) |
| Docker and browser | Docker Compose and PostgreSQL readiness, preserved-volume restart, and existing application flows passed. Chromium saved a report, downloaded CSV and PDF, and verified audit history across the 1440, 768 and 390 px layouts. [Hosted Compose and Chromium](https://github.com/salma3dnan/invisible-revenue/actions/runs/48563671542) |
| Financial regression | The accepted evaluation retained all 60 seeded findings, 105 legitimate controls, and source SHA-256 `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`. It retained MYR 69,541.35 suspected exposure, MYR 1,500.00 outstanding receivables, MYR 1,125.00 unallocated cash, and MYR 0.00 verified recovery. |
| Screenshots | The captures below show the actual reporting and export interface with a disposable synthetic organization. |
| Remaining limitations | A shared-receipt refund with ambiguous allocation remains an exception. Crediting or voiding an invoice does not itself prove a bank reversal. Accepted legacy receivable controls are tied to the stored run and fingerprint. They do not contain an itemized register of arrangements. Investigation and source cutoffs are shown separately. |
| Persistence and scope | GitHub refs for `main` and all Phase 3–7 recovery branches match pre-Phase 8 values. Phase 9 awaits explicit architect acceptance. |

### Phase 8 Chromium screenshots

| Screen | Capture |
| --- | --- |
| Report creation | [Desktop](docs/design/screenshots/phase8-report-index-desktop.png) |
| Saved report and exports | [Desktop](docs/design/screenshots/phase8-report-desktop.png) · [Tablet](docs/design/screenshots/phase8-report-tablet.png) · [Mobile](docs/design/screenshots/phase8-report-mobile.png) |
| Organization audit history | [Mobile](docs/design/screenshots/phase8-audit-mobile.png) |

## Phase 9 findings register

| ID | Severity | Component | Reproduction and evidence | Root cause and correction | Retest |
| --- | --- | --- | --- | --- | --- |
| QA-01 | High | Recovery verification | Import a corrective invoice, a funded receipt and a posted refund dated tomorrow. Phase 8 returned HTTP 422 for today's verified settlement. | The aggregate checks included future and pre-document source movements. The verification now applies eligible posting windows, including to duplicate-application checks. | SQLite and PostgreSQL workflow tests returned 201 after the fix. The fixture also exercises shared-receipt ambiguity. |
| QA-02 | High | Frontend build dependencies | npm audit flagged PostCSS 8.4.31 in the resolved Next.js dependency graph. It listed GHSA-qx2v-qp2m-jg93, GHSA-6g55-p6wh-862q, GHSA-fxqj-rqcc-2cmp and GHSA-r28c-9q8g-f849. | The transitive version came from Next.js. The override and committed lockfile resolve PostCSS 8.5.34. Docker and CI now install from that lockfile. | npm audit reported zero advisories after the override. |

### Phase 9 measured workload

`docs/testing/phase9_workload.py` timed the interactive proxy and
FastAPI API on the Cloud runtime with Python 3.12.14, PostgreSQL 16.16
in Docker, a two-vCPU cgroup quota and an 8 GiB memory limit. One
disposable organization imported 64,135 deterministic source rows
(3,426,249 CSV bytes). The browser QA ran during part of the workload.
These are observed request times from one run.

| Operation | Measured |
| --- | --- |
| Largest individual source import by elapsed time | 11.14 s for service deliveries |
| Detection | 1.41 s for 60 findings |
| Contract page at offset 700 / finding page | 15.3 ms / 24.4 ms |
| Save report | 53.5 ms |
| Findings CSV / PDF | 21.6 ms / 141.0 ms, 51,093 / 26,876 bytes |
| Six concurrent findings reads | 180.2 ms wall, all HTTP 200 |
| Report blocked by a held PostgreSQL organization lock | HTTP 503 after 5.05 s |
| Report after releasing the lock | HTTP 201 in 83.8 ms |

The workload reproduced the accepted source fingerprint. The
existing API tests enforce pagination, the 10 MiB decoded file
limit, report section limits, and repeatable export results.
Production capacity and scaling depend on the deployment environment.

### Phase 9 dependency and credential checks

`npm audit --json` on the frontend lockfile reported zero advisories
after the PostCSS override. The Python environment scan used
`pip freeze` from the installed backend environment and
`pip-audit --disable-pip --no-deps` against every pinned entry.
The PyPI advisory scan returned zero known advisories across 33
entries. The tracked-file check found the example environment file
and credential migration. A narrow check found no tracked private
key, GitHub token or AWS access key patterns. These checks are a
point-in-time result and do not certify deployed secrets or controls.

### Phase 9 follow-up defects

| ID | Severity | Component | Reproduction and evidence | Root cause and correction |
| --- | --- | --- | --- | --- |
| QA-03 | Moderate | Dossier accessibility | Axe reported `landmark-unique` on desktop and mobile in the full browser workflow. | Both complementary regions were unnamed. The workspace navigation and investigation review now have distinct accessible names. |
| QA-04 | High | Corrective invoice verification | Import a valid current invoice and an additional line dated tomorrow. The SQLite regression reproduced HTTP 422 while recording the correction. | Invoice validation summed future lines before they were eligible. The selection now respects the same current-date cutoff as settlement verification. |

## Phase 9 acceptance matrix

The [tested implementation](https://github.com/salma3dnan/invisible-revenue/commit/ff0907cde28215f63873b90cfb7ac4c9bfb5885b) is based on accepted
Phase 8 handover `7ab9e8e950695842f7ac7e837a808868077304aa`.
All previous recovery branches were independently checked on GitHub.

| Gate | Evidence |
| --- | --- |
| Financial integrity | All four rule families reproduced 15 seeded findings each, with 105 legitimate controls and source SHA-256 `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`. Automated assertions pin the fingerprint and controls of MYR 69,541.35 suspected exposure, MYR 1,500.00 outstanding receivables, MYR 1,125.00 unallocated cash and MYR 0.00 verified recovery in the accepted fixture. |
| Money and settlement evidence | The HTTP lifecycle covers duplicate allocation denial, genuine correction evidence, cross-run exposure claims, shared-receipt ambiguity, partial refunds, a full source void and concurrent reconciliation. The browser verified MYR 150.00, posted a MYR 40.01 refund and showed MYR 109.99 in net verified recovery. |
| Historical and export consistency | Previously saved report values persisted through subsequent decisions and settlement adjustments. CSV rows summed to displayed totals. Repeated CSV and PDF bytes matched and four PDF types generated. |
| Tenant, permission and session audit | Anonymous, foreign-tenant, member and owner paths exercised. Tests covered expiration, logout, cross-tenant report and export IDs, owner-only mutations, member downloads, literal search punctuation, rejection before upload processing, upload limits, same-origin policy, no-store responses and export attribution. Browser logout invalidated both navigation and API access. |
| Browser workflow | Chromium ran the actual registration, onboarding, import validation, detection, findings, dossier comparison, case review, corrective invoice, recovery, adjustment, report, exported downloads, audit and logout against PostgreSQL. |
| Accessibility and responsive QA | 25 axe scans of fully loaded screens across 1440, 1280, 768 and 390 CSS px reported zero violations after distinct dossier landmark labels were added. Keyboard checks exercised the skip link and focus landing in main content. Tests checked error announcement, labels, reduced motion and page overflow. Visual checks reviewed the rendered layouts. Screen reader testing and a comprehensive conformance audit remain open. |
| Dependency and secret checks | Frontend npm audit returned zero advisories with the PostCSS override. The installed backend PyPI scan returned zero across 33 entries. Scoped Git pattern checks found no tracked private keys or provider tokens. |
| Performance and failure recovery | The measured 64,135-row workload and timeout recovery are documented above. Hosted Compose verified startup, readiness and restart with preserved volumes. |
| Backend, database and deployment regression | 42 standard tests and 18 PostgreSQL tests passed. SQLite and PostgreSQL exercised the application contract. Hosted PostgreSQL exercised migration upgrade, downgrade and upgrade. Frontend checks ran npm audit, the Next.js production build and TypeScript. [Foundation checks](https://github.com/salma3dnan/invisible-revenue/actions/runs/48569145402) · [Compose and browser](https://github.com/salma3dnan/invisible-revenue/actions/runs/48569145345) |
| Visual evidence | Selected final Chromium captures appear below. Full browser and axe output is available in the hosted workflow artifact. |
| Defects and fixes | QA-01 and QA-04 passed on SQLite and PostgreSQL. QA-02 passed npm audit and the locked frontend workflows. QA-03 passed desktop and mobile axe retests. Fix checkpoints are linked below. |
| Release recommendation | Ready for senior architect review and deployment preparation. Production TLS, deployed-origin policy, secrets, monitoring, backup restoration and capacity at deployment load belong to the production environment. Source records continue to lack independent bank IDs. |

### Phase 9 Chromium evidence

| Screen | Capture |
| --- | --- |
| Landing | [Desktop](docs/design/screenshots/phase9-landing-desktop.png) · [Mobile](docs/design/screenshots/phase9-landing-mobile.png) |
| Executive overview | [Desktop](docs/design/screenshots/phase9-overview-desktop.png) · [Mobile](docs/design/screenshots/phase9-overview-mobile.png) |
| Findings register | [Desktop](docs/design/screenshots/phase9-findings-desktop.png) |
| Revenue Evidence Dossier | [Desktop](docs/design/screenshots/phase9-dossier-desktop.png) · [Mobile](docs/design/screenshots/phase9-dossier-mobile.png) |
| Financial records | [Mobile](docs/design/screenshots/phase9-records-mobile.png) |
| Settlement reconciliation | [Mobile](docs/design/screenshots/phase9-reconciliation-mobile.png) |
| Reports and exports | [Desktop](docs/design/screenshots/phase9-report-desktop.png) · [Tablet](docs/design/screenshots/phase9-report-tablet.png) |

QA-01 is fixed in the [financial QA checkpoint](https://github.com/salma3dnan/invisible-revenue/commit/3c19dbf54b59d157774b0bbb0fbc4faf99e60730).
QA-02, QA-03 and QA-04 are fixed in the [release verification checkpoint](https://github.com/salma3dnan/invisible-revenue/commit/186114feaa1a631af220d6099faf57f3870b4d59).

Reproduce with `python -m pytest -q` in `backend`, `npm ci`,
`npm run build` and `npx tsc --noEmit` in `frontend`.
For the browser, run `docs/testing/phase7_browser_acceptance.py`
against Compose using `PHASE9_AXE_PATH` set to the absolute path
to the locked `frontend/node_modules/axe-core/axe.min.js`.
`docs/testing/phase9_workload.py` targets a disposable stack via
`FOUNDATION_BASE_URL`. Set `PHASE9_DATABASE_URL` to that stack's
disposable PostgreSQL connection to enable the lock test.

## Phase 10 — Repository recovery and production stack checkpoint

GitHub branch enumeration and local cloning confirmed that
`phase10-deployment` and `phase9-quality-assurance` pointed to
`9e55d73da07f8576405620fffa0600ca2af4bc82`. No dirty checkout was
recovered. Production configuration is additive. The accepted
`a81a0f1d0002` migration and financial logic were preserved.
`git diff --check` passed. PostgreSQL, HTTPS, browser and rollback
verification are pending at this checkpoint.

### Phase 10 release automation checkpoint

- Local baseline pytest passed 42 tests, with 18 PostgreSQL cases
  skipped before the database was available. npm audit returned zero
  advisories. npm build and TypeScript passed using standalone output.
- The Cloud Docker build initially lacked the session CA. Retrying
  with a BuildKit secret resolved registry TLS and hit the Cloud
  filesystem quota. Production Compose testing was moved to the
  GitHub Actions candidate workflow. A hybrid Cloud stack with a
  PostgreSQL container and host-run FastAPI, standalone Next.js and
  Caddy was started for independent HTTPS verification.
- External host credentials, DNS, validated public TLS, release job
  execution and external browser verification remain pending.

### Phase 10 disposable HTTPS verification

- Ran Alembic upgrade from an empty PostgreSQL 16 database, downgraded
  to the foundation revision, and upgraded again to `a81a0f1d0002`.
  Python 3.12 `pytest -q -s` with `PHASE3_TEST_DATABASE_URL` set to
  that migrated database finished with 60 passed. The suite covered
  session expiry and logout, tenant reads, cross-tenant denial and
  owner-only writes.
- The full synthetic PostgreSQL regression reproduced 60 findings,
  105 legitimate controls, MYR 69,541.35 suspected exposure,
  MYR 1,125.00 unallocated cash, MYR 1,500.00 outstanding receivables,
  and MYR 0.00 verified recovery. Source SHA-256 was
  `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`.
- The acceptance browser reached a standalone Next.js production
  build through Caddy with an internal CA, connected to FastAPI and
  a PostgreSQL 16 container. Curl separately verified the internal
  CA and hostname. Liveness/readiness returned 200, foreign Origin
  returned 403, and accessing the tenant API without an application
  session returned 401. After scoping the edge gate, the landing page
  returned 200 and an unauthenticated request to login returned 401.
- Chromium exercised registration, import validation, detection,
  evidence, recovery, exports, audit and logout. The secure session
  cookie was named `__Host-ir_session` with Secure, HttpOnly,
  SameSite=Strict and path `/`. All 25 axe scans reported zero
  violations. The small browser fixture verified MYR 150.00, with
  MYR 109.99 remaining after a MYR 40.01 posted refund.
  [Desktop findings](docs/design/screenshots/phase10-https-findings-desktop.png)
  and [mobile detection](docs/design/screenshots/phase10-https-detection-mobile.png)
  are genuine browser captures from the disposable stack.
- A PostgreSQL custom dump of that test stack restored into a
  separate database on the disposable instance. Revision and six
  table counts matched, including 2 organizations, 2 accounts,
  4 customers, 3 contracts, 35 invoices and 35 payments. The
  separate-container drill is part of the hosted production-stack job.
- Earlier attempts hit the Cloud disk quota and an initial browser
  harness DNS mismatch. The final tests used a fresh migrated
  regression database and resolved fixture requests in the browser
  itself. No public certificate, external deployment, external
  monitoring or host rollback has been verified.

### Phase 10 release control tests

A disposable Git repository and mocked Docker and curl commands
exercised the host release script. A first successful release wrote
the known-good SHA. A failed cutover with identical migrations took
a pre-release backup and invoked the previous Compose revision,
leaving the recorded live SHA unchanged. A failed cutover with
changed migrations generated a distinct backup, stopped the gateway
and kept it closed for operator recovery. This verified shell control
flow. The external host and public-certificate check require a live
release.

A separate production FastAPI smoke test rejected missing, loopback
HTTP, noncanonical and path-bearing origins. It returned HTTP 200
for liveness, a generic HTTP 503 for readiness with PostgreSQL
unavailable, and HTTP 404 for OpenAPI. The disposable PostgreSQL
application role had superuser, role creation and database creation
disabled.

## Phase 10 acceptance matrix

| Requirement | Verified state | External release work |
| --- | --- | --- |
| Frontend and FastAPI | Standalone Next.js and private FastAPI ran over the same-origin proxy in the production Compose stack. | Deploy to the authorized host. |
| PostgreSQL and migrations | PostgreSQL 16 connectivity, private networking, app role and Alembic `a81a0f1d0002` passed in disposable environments. | Provision a persistent volume on the selected host. |
| HTTPS and sessions | Internal CA certificate, HTTP redirect, gated workspace, secure cookie, logout and cross-origin rejection were exercised. | Obtain and validate the public certificate on the real DNS name. |
| Secrets and authorization | Runtime credentials are supplied through a restricted host file, with CI SSH material in environment secrets. Tenant isolation and role enforcement passed automated tests. | Provision the production secrets and restricted release key. |
| Health and logging | Liveness, schema readiness, sanitized failures and route-template logging were exercised. | Connect external monitoring and configure retention. |
| Backup and restore | PostgreSQL custom archive restored into a separate, disconnected database container and matched the source controls. | Schedule protected off-host backups and drill recovery on the chosen host. |
| Rollback | Runbook and release branches verified with mocked infrastructure, including the maintenance stop when migrations differ. | Validate an operational rollback after deployment. |
| CI/CD | [GitHub Actions run 48628660345](https://github.com/salma3dnan/invisible-revenue/actions/runs/48628660345) passed backend, frontend and production-stack jobs on `6e7066343fa1924a2e01afec232d685037fd6f66`. Release was skipped on the push trigger as configured. | Dispatch the release with the configured environment and SSH connection. |
| Browser and synthetic data | Playwright ran the full workflow in the hosted disposable stack and recorded 25 axe scans with zero violations. The full original fixture matched the accepted financial controls. | Verify the actual public origin and initialize the hosted synthetic demo. |
| Documentation | [Release runbook](deploy/README.md), architecture and recovery records are published on the deployment branch. | Record the real URL, host, capacity, cost and final acceptance evidence. |

The Cloud environment had no authorized hosting identity or deployment
secrets. GitHub's public deployment history returned an empty list.
No external infrastructure was provisioned and no hosting charge was
incurred.

The production-stack job verified the revised public landing and gated
login, the migration and secure browser workflow, a disconnected
restore drill and a volume-preserving restart. Run
[48627699451](https://github.com/salma3dnan/invisible-revenue/actions/runs/48627699451)
also passed on the earlier gated-stack checkpoint. The final handoff
adds the separately tested host release wrapper checks and evidence.
The application, production Compose stack and CI definition are the
same as on the final hosted test revision.

## Zero-cost hosting verification — 2026-12-10

Read current provider documentation and verified ARM64 registry
manifests for all four production base or service image tags with
`docker buildx imagetools inspect`. The frontend lockfile has ARM64
musl packages for SWC and Sharp. The Compose and financial sources
were kept at the accepted baseline. The Cloud environment status
reported no outbound identities or deployment secret bindings.
Native ARM, DNS, public TLS, recurring billing and hosted acceptance
checks are pending an authorized account and VM.

## Card-free candidate

Resumed at `ff3f2fd` and selected one Render Free service with Next.js
and FastAPI on loopback, plus a direct verify-full Neon PostgreSQL
connection. Local pytest reported 42 passed and 18 PostgreSQL-specific
skips. Shell syntax and diff checks passed. The Phase 10 workflow now
builds the Render image and checks TLS-verified PostgreSQL, migrations,
the invitation gate, origin rejection and the secure session cookie.
Provider credentials, account eligibility on signup, billing evidence
and public browser verification remain pending.

The first hosted Render smoke run built the image, migrated over verified
PostgreSQL TLS, and reached successful registration. Its cookie assertion
called ripgrep, which was absent on that runner. The assertion now uses
grep and the test container uses the Render Free 512 MB memory limit.

The corrected [card-free-stack job](https://github.com/salma3dnan/invisible-revenue/actions/runs/48637478445/job/149477665827)
passed on `5ab1286`. It built the Render image, applied the accepted
migration over verified TLS to disposable PostgreSQL, and exercised
the same-origin proxy, gate, foreign-origin rejection and secure
session cookie with a 512 MB container memory setting. The existing
[production-stack job](https://github.com/salma3dnan/invisible-revenue/actions/runs/48636894495/job/149475591716)
also passed on the same application source, including browser and
backup restoration checks on the Compose reference stack. These
runs did not use live Render or Neon accounts.

## Phase 10 Render startup recovery — 2026-12-11

The owner supplied a successful Render Docker build followed by a
generic configuration failure on `5f777209`. No individual failed
setting is confirmed. The public HTTPS URL served Render's wake-up
screen and direct landing/readiness checks timed out.

- `cd backend && python -m pytest -q tests/test_render_start.py`
  passed 72 validation and error-reporting tests. The complete
  backend command passed 114 cases with 18 PostgreSQL-specific skips.
- The Phase 3, detection, identity and workspace PostgreSQL regression
  command from `.github/workflows/ci.yml` passed 18 cases with 6
  SQLite cases deselected. A fresh PostgreSQL 16 database migrated
  to `a81a0f1d0002`.
- The accepted fixture reproduced 60 findings, 105 legitimate
  controls, MYR 69,541.35 suspected exposure, MYR 1,125.00 unallocated
  cash, MYR 1,500.00 outstanding receivables and MYR 0.00 verified
  recovery. Source SHA-256 was
  `1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`.
- Shell syntax and diff checks passed. The Cloud Docker build first
  hit missing trust for the build proxy. A temporary BuildKit CA
  mount restored package verification, then the local Docker
  storage limit stopped the build. The exact committed Dockerfile
  subsequently passed on the GitHub Actions runner.
- [Phase 10 deploy CI run 48734157219](https://github.com/salma3dnan/invisible-revenue/actions/runs/48734157219)
  passed the card-free stack, production stack, backend and frontend
  on `7949d9f6b63120df443556efa74ff58994280b9f`. The card-free
  job logged a sanitized rejection of the untrusted fixture
  certificate, then passed schema readiness, proxy, gate and cookie
  checks using verify-full TLS and channel binding under 512 MB.
  The production stack completed the Chromium workflow, 25 axe
  checks with zero violations, a PostgreSQL backup and isolated
  restore, and a restart with matching revision and row counts.

### Current Render and Neon acceptance

| Requirement | State at diagnostic publication |
| --- | --- |
| Runtime startup validation and redaction | Locally tested. The actual Render setting remains to be identified from the new logs. |
| Render Docker build and verified TLS migration | Card-free CI passed with PostgreSQL 16 and the accepted migration. Live Neon migration pending. |
| Public HTTPS and application readiness | Render wake-up screen observed. Application readiness pending. |
| Invitation gate, secure cookie and tenant isolation | Card-free CI and PostgreSQL identity and workspace regression passed. Hosted verification pending. |
| Persistence, backup and isolated restore | Disposable Compose CI passed on the candidate. Live Neon evidence pending. |
| Synthetic financial workflow | Accepted PostgreSQL fixture reproduced. Hosted browser workflow pending. |
| Free plans and RM 0 | Owner reports Free resources. Actual provider plans, usage and billing pending independent verification. |

Deploy `7949d9f6b63120df443556efa74ff58994280b9f` manually using
[the Render and Neon runbook](deploy/CARD_FREE.md).

## Live Neon migration and Caddy execution recovery

The owner reported that commit `7949d9f6b63120df443556efa74ff58994280b9f`
built and validated on Render after the database URL correction. Live
Neon connected and Alembic applied revisions through `a81a0f1d0002`.
The next restart required no migrations. Next.js started on
`127.0.0.1:3000`. The startup shell failed to execute Caddy with
`Operation not permitted` (126), including on the next restart.
The live logs were supplied by the owner.

Local Docker export showed mode 0755 and an effective and permitted
`CAP_NET_BIND_SERVICE` on the stock `caddy:2.10-alpine` executable.
A minimal cross-stage copy retained the same capability xattr. The
original executable ran under default Docker capabilities. As UID
65534 with `--cap-drop ALL --security-opt no-new-privileges:true` it
failed in the startup shell with 126. A plain copy into a new file ran
as that same UID under the same flags. The Render image now uses such
a copy and keeps the existing non-root user and high listener port.

The restricted container regression checks the final file xattrs,
UID, capability bounding set, new-privileges flag and actual Caddy
execution, then exercises TLS startup, migration and the web stack.
Render redeployment and public acceptance are still pending.

The first [restricted image job](https://github.com/salma3dnan/invisible-revenue/actions/runs/48749137169/job/149860200461)
ran Caddy successfully with all capabilities dropped, verified TLS
readiness and reached HTTP 201 registration. The immediate post-restart
health probe received a TCP reset while the listener was coming back.
The bounded restart probe now retries transient connection errors,
including that reset, before testing the persisted login.

The [corrected restricted job](https://github.com/salma3dnan/invisible-revenue/actions/runs/48749598616/job/149861747531)
passed on `e96712065ba80a66c85782cfcf9da4212b459b4e`. It verified the
final binary had no capability xattr, then ran the full Render image
as UID 65534 under a 512 MB limit with a zero capability bounding set
and no new privileges. Health and gated readiness returned 200, the
TLS, secure cookie and origin checks passed, and the same test account
could sign in after restart. The disposable database survived the
restart. Locally, dropping only `NET_BIND_SERVICE` reproduced stock
Caddy's 126, while applying only no-new-privileges did not. The fixed
cross-stage layer was independently inspected as 0755 with no
capability xattr. The Cloud Docker disk limit prevented starting the
extra cross-stage fixture locally. The hosted job verified execution
of the actual final Render image.

Render now needs a manual deployment of
`e96712065ba80a66c85782cfcf9da4212b459b4e`. The deployed Render runtime
and public-domain workflow are pending that action.

The [regression run on the same application and image sources](https://github.com/salma3dnan/invisible-revenue/actions/runs/48749137169)
passed the backend, frontend and production-stack jobs. Backend CI
reported 114 regular tests and 18 dedicated PostgreSQL tests passed.
The accepted fixture still produced 60 findings, 105 legitimate
controls, MYR 69,541.35 suspected exposure, MYR 1,125.00 unallocated
cash, MYR 1,500.00 outstanding receivables and MYR 0.00 verified
recovery. Source SHA-256 remained
`1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`.
The Render image and application are identical on the corrected
revision. The intervening changes adjusted the restart probe and
recorded evidence.

## Public portfolio demo

The owner reported that Render was live after the restricted Caddy
fix and that the landing page and invitation gate responded.
The new `/demo` workspace exposes an overview, filterable findings,
source evidence dossiers and a report from an immutable snapshot.
The generator imports only synthetic files into a fresh in-memory
database. The snapshot check reproduced four findings, MYR 2,449.06
of suspected exposure, MYR 100.00 of receivables, MYR 75.00 in
unallocated cash and MYR 0.00 of verified recovery. It is separate
from the accepted full-size financial regression fixture.

Public navigation does not prefetch the private workspace or sign-in
page. The browser test opens the demo in separate credential-free
desktop and mobile contexts and checks for private background API
requests, authentication challenges, cookies and accessibility
violations. Gateway tests deny POST, PUT and DELETE to demo routes
and confirm private API routes still require the invitation gate.
Public Render verification awaits the manual deployment.

[Phase 10 CI run 48787240973](https://github.com/salma3dnan/invisible-revenue/actions/runs/48787240973)
passed all four jobs on `c414631bfa847e3f68f757f596930e0594ecc300`.
The Render-format container verified demo access, mutation denial,
private gating, secure cookies and persistence after restart.
The HTTPS Compose browser suite passed anonymous overview, findings
filter, dossier and report checks with no authentication challenges,
private background requests, cookies, JavaScript errors, page overflow
or axe violations on the captured views. The [browser artifact](https://github.com/salma3dnan/invisible-revenue/actions/runs/48787240973/artifacts/16524196828)
contains six demo captures. The desktop overview and mobile dossier
were visually reviewed. The private browser suite passed 25 axe
checks with zero violations. Isolated PostgreSQL restoration passed.

The backend passed 114 regular and 18 dedicated PostgreSQL tests.
The full accepted financial fixture retained 60 findings, 105 legitimate
controls, MYR 69,541.35 suspected exposure, MYR 1,125.00 unallocated
cash, MYR 1,500.00 outstanding receivables, MYR 0.00 verified recovery
and source SHA-256
`1ff0ac03bf0180a5306df62469999d34dcd4fa8406153cf615e7ac27ce3f4db8`.
The database migration head, tenant authorization and live environment
settings remain at the accepted baseline.
