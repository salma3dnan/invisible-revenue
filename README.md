# Invisible Revenue

**Financial Intelligence Archive** — an evidence-led revenue assurance and investigation platform. **Current status: technical foundation, not a completed finance product.** Read `AGENTS.md`, `PROJECT_STATUS.md`, `IMPLEMENTATION_PLAN.md`, and original directives in `docs/` before development.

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

Configured (not executed in the current runtime): PostgreSQL 16, Alembic initial migration on API startup, API on `http://127.0.0.1:8000`, Next.js shell on `http://127.0.0.1:3000`.

### Frontend and checks

```bash
cd frontend
npm install --no-audit --no-fund
npm run build
npx tsc --noEmit
```

`.github/workflows/ci.yml` configures backend/PostgreSQL and frontend build/typecheck checks; inspect actual GitHub Actions runs rather than assuming they pass. npm registry DNS was unreachable in the current runtime. No authentication, financial findings, real payments, live database imports or deployment are implemented. All public demonstrations must use fictional data.
