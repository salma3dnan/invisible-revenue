# Deploy the gated synthetic demonstration

> The active Phase 10 path is the [card-free Render and Neon release](CARD_FREE.md). The Compose host runbook below is retained for reference.
The Phase 10 candidate runs Caddy, a Next.js standalone server, FastAPI
and PostgreSQL 16 on one Linux host. Caddy exposes TCP 80 and 443.
Next.js forwards the existing allowlisted APIs to FastAPI. PostgreSQL
has a persistent volume and a private Docker network shared with
FastAPI and the one-shot Alembic service. The database application role
owns the application database without cluster administrator privileges.
The accepted migration head is `a81a0f1d0002`.

## Prerequisites

Use an authorized Linux host with Docker Engine and Compose v2, Git,
Bash, curl, enough disk for image builds and retained backups, DNS for the
demo hostname, and inbound TCP 80 and 443. The cost depends on the
host, DNS and backup storage supplied by the project owner. Caddy can
obtain a public certificate automatically when the hostname and ports
are reachable. The landing page and design reference are public. The
workspace and account APIs require separate HTTPS gate credentials.
Each invited viewer registers their own account and organization.

Clone the repository to `/srv/invisible-revenue/source`. Provision
`/srv/invisible-revenue/production.env` from `production.env.example`,
owned by the release user with mode 0600. Set the real DNS name and
generate separate random database passwords with `openssl rand -hex 32`.
Generate the gateway hash interactively with
`docker run --rm -it caddy:2.10-alpine caddy hash-password` and quote
the hash as shown in the template. Share the gate password privately.
Use Docker operator access only for trusted administrators, as it can
read environment-backed container credentials. Leave `IR_TLS_DIRECTIVE`
unset on the external host so Caddy obtains and renews a public
certificate. The internal CA setting is for isolated integration tests.

## Release

Install a reviewed copy of `release.sh` as
`invisible-revenue-release` on the host, with restricted SSH access to
the release account. Run it with the exact SHA that passed Phase 10
CI. The release script locks concurrent releases, builds images,
takes a pre-release database snapshot when upgrading, waits for
migration and application readiness, and checks the landing page using
the real hostname and the host trust store. The host keeps its current
commit in `/srv/invisible-revenue/current`.

For deployment through GitHub Actions, configure the `phase10-demo`
environment and restrict it to the deployment branch. Set
`IR_RELEASE_HOST` as `user@hostname`, and store the restricted
`IR_RELEASE_SSH_KEY` and independently verified
`IR_RELEASE_KNOWN_HOSTS` as environment secrets. Dispatch
**Phase 10 deployment** from `phase10-deployment` with **deploy**
enabled. Its release job runs after the regression and HTTPS stacks
pass. Restrict the release account's SSH key to the reviewed release
command and disable forwarding on the host. Keep host maintenance and
Docker rights scoped to this dedicated demo host.

After the release, check the public HTTPS certificate and HTTP
redirect. With gate credentials, check `/api/health` and
`/api/ready`. Verify the browser can register, create a fresh tenant,
load the workspace, sign out and receive HTTP 401 for authenticated
API routes after logout. Verify a cross-origin mutation is rejected
and cookies use `__Host-ir_session`, Secure, HttpOnly,
SameSite=Strict and path `/`. Save desktop and mobile evidence.
Use the Phase 10 workflow for the disposable end-to-end test. Run
the browser acceptance script against an external host only when
authorized to create synthetic test accounts and financial records.

## Synthetic data

Use a new self-created demonstration organization and the existing
deterministic generator. From `backend`, run
`python -m app.phase3_generate /absolute/path/to/demo-fixture` to generate it.
Upload the generated CSVs through the workspace in import dependency
order (see the Phase 3 material in ARCHITECTURE.md), and run detection as
of 2025-12-31. The default seed and dimensions are the accepted fixture.
Ground-truth labels stay outside the app. Give reviewers their own
accounts and organizations so modifications stay tenant-scoped. The
existing operator command `python -m app.phase3_seed` also supports
registered synthetic tenants for isolated seed and reset drills.

## Monitoring, backups and rollback

Check `docker compose ps` and review the `gateway`, `api` and
`migrate` logs using the release checkout and env file. Configure
external HTTPS and authenticated readiness monitors with credentials
held by the monitoring service. API request logs record route templates,
status and latency. Keep logs and backup files access-controlled.
Set log retention at the Docker daemon and alert on failed readiness,
certificate expiry, low disk space and missed backups.

Schedule `bash deploy/backup.sh /absolute/path/unique.dump` with
`IR_ENV_FILE` pointing to the selected host configuration. The script
writes a PostgreSQL custom archive with mode 0600 and fails if the
destination already exists. Copy it to authorized encrypted off-host
storage, set a retention policy, and use `deploy/verify-restore.sh`
to drill restorations in a disconnected PostgreSQL 16 container. Run
`deploy/verify-state.sql` against the source at the backup cutoff
with writes paused to obtain the expected state argument. Keep the
archive and the application SHA together. Restore drills validate
revision and selected row counts and use role-independent restore
for the scratch database.

A failed release with identical migration files attempts to start
the previous code. To roll back a healthy application release with
unchanged migrations, run the host release command with the previous
verified SHA. If migrations differ, pause access and assess schema
compatibility before redeploying. For database recovery, restore the
pre-release archive into a fresh, isolated PostgreSQL instance as the
matching application owner and verify schema and financial records
before switching traffic. Keep the failed instance and archive for
review. The single-host cutover uses a maintenance window.

For the RM 0 hosting decision, verified provider limits and access
steps, see [Phase 10 zero-cost hosting](FREE_HOSTING.md).
