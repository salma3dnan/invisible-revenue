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
