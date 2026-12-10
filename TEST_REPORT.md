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
