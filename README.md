# Invisible Revenue

**Financial Intelligence Archive** — an evidence-led revenue assurance and investigation platform. **Current status: Phase 10 deployment preparation on `phase10-deployment`.** Read `AGENTS.md`, `PROJECT_STATUS.md`, `IMPLEMENTATION_PLAN.md`, and original directives in `docs/` before development.

### Backend

```bash
cd backend
python -m pip install -r requirements.txt
python -m pytest -q
uvicorn app.main:app --reload
```

`GET /health` reports process liveness. `GET /health/ready` checks an explicitly configured `DATABASE_URL` and returns 503 if the database is not queryable.

### Local Docker development

```bash
cp .env.example .env
# Replace the demonstration password in the ignored .env file.
docker compose up --build
```

Compose starts PostgreSQL 16, applies Alembic migrations and serves the web
application on `http://localhost:3000` and API on `http://localhost:8000`.
Open `/register` to set up an interactive account and organization, then
open `/workspace` to select the organization and reach the financial
workflow. The workspace supports source imports, detection, evidence
review, documented corrective actions and verified settlement.

Open **Reports** to save a current or historical financial snapshot,
compare detection runs, navigate supporting records, and download
CSV or PDF. Open **Audit history** to see report downloads and other
recorded activity. The **Recovery** workspace lets owners reconcile
settlement changes and shows exceptions that need manual review.

### Frontend and checks

```bash
cd frontend
npm ci --no-audit --no-fund
npm run build
npx tsc --noEmit
```

`.github/workflows/ci.yml` runs backend, PostgreSQL, migration and frontend
checks. The Compose acceptance workflow exercises the application in
Chromium. See [TEST_REPORT.md](TEST_REPORT.md) for acceptance evidence.
Use fictional data in public demonstrations.

### Deployment

See the [Phase 10 deployment runbook](deploy/README.md) for the HTTPS
demonstration stack, release workflow, secrets, backup drills and rollback.
