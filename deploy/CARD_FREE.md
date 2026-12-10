# Card-free Phase 10 release

The current deployment candidate is one Render Free Docker web service
and one permanent Neon Free PostgreSQL project. Use the Render-assigned
HTTPS hostname. The target recurring cost is RM 0. Verify the account
plans, absence of a payment method, and current usage before release.

## Provider selection

- Render documents Free services operating without a payment method.
  A particular account's signup or anti-abuse checks remain unknown
  until onboarding. Stop if the account asks for payment verification.
  The single service fits the shared 750 instance-hours per calendar
  month (a full 31-day month is 744 hours). It has 512 MB RAM and an
  ephemeral disk. It spins down after 15 idle minutes and wakes in
  about a minute. Usage exhaustion can suspend the service or
  disable builds. Heavy external traffic can also cause suspension.
  [Render Free](https://render.com/docs/free) ·
  [Render pricing](https://render.com/pricing)
- Neon advertises a permanent, card-free Free plan. Use a signed-in
  Free project with 1 GB PostgreSQL storage, 100 CU-hours and 5 GB
  public transfer per project per month. Compute suspends after five
  idle minutes and when its compute allowance runs out. The restore
  history is up to six hours and limited to 1 GB of changes. Use a
  normal project rather than temporary claimable database provisioning.
  [Neon pricing](https://neon.com/pricing) ·
  [Neon plans](https://neon.com/docs/introduction/plans)
- Vercel Hobby is eligible for personal or noncommercial workloads.
  Splitting the app would require a deployed HTTPS proxy boundary and
  validation of the existing 10 MiB import and export flow against
  Vercel's documented 4.5 MB function payload limit. Keeping both
  processes in one Render service reuses the current same-origin
  Next.js proxy and keeps FastAPI on loopback. Two Render Free web
  services would share the same 750-hour allowance.
  [Vercel Hobby](https://vercel.com/docs/plans/hobby) ·
  [Vercel function limits](https://vercel.com/docs/functions/limitations)

## Account access required

1. Register or sign in at [Render](https://dashboard.render.com/) and
   [Neon](https://console.neon.tech/) using card-free account setup.
   Keep the plans Free and leave billing details blank. Authorize the
   repo in Render with access limited to the Invisible Revenue project.
2. Grant deployment access through an approved provider connection or
   signed-in handoff. Share only nonsecret service or project
   identifiers in chat. Enter database and gate credentials in the
   provider's secure environment settings.

## Release configuration

Import the root `render.yaml` from `phase10-deployment` in Render or
create the equivalent Free Docker web service. Build from the repo
root with `deploy/Dockerfile.render` and health path `/healthz`.
Use a Neon PostgreSQL 16 project if that version is offered and
select a region close to the Render service. Use the direct endpoint
with a dedicated project database and owner role. Set:

- `APP_ORIGIN` to the exact assigned HTTPS URL with no trailing slash.
- `DATABASE_URL` to the direct Neon connection string, with driver
  `postgresql+psycopg://`, provider-escaped credentials, and query
  parameters `sslmode=verify-full` and
  `sslrootcert=/etc/ssl/certs/ca-certificates.crt`. Keep other
  provider-recommended parameters where compatible.
- `IR_GATE_USER` to an invite username. Use
  `caddy hash-password` interactively to generate the bcrypt value
  for `IR_GATE_HASH`. Paste the hash as issued, including dollar
  signs. Share the plaintext gate passphrase only with demo invitees.

Deploy a tested commit manually after the environment is configured.
Alembic runs before the proxy opens, including after cold starts.
Render terminates HTTPS. Caddy exposes the landing and design
reference publicly, gates the application and proxies through
Next.js to FastAPI on loopback. The accepted app cookie, origin
validation and tenant controls still apply. `/healthz` returns
generic database and migration readiness for the platform.
The deployment limits concurrent password hashing to one operation
while retaining the accepted scrypt parameters. Verify memory and
latency under the synthetic workload on the actual Free instance.

## Backup, restore and live acceptance

Use PostgreSQL client tools matching the server major version and the
direct TLS endpoint. Store credentials in a protected libpq service
configuration or credential store. From an authorized client, run
`pg_dump --dbname=service=ir-demo --format=custom --file=ir-demo.dump`.
Confirm mode 0600 and move the archive to approved encrypted storage
outside the Render filesystem and the Neon project. Check the archive
with `pg_restore --list ir-demo.dump`. Restore to a separate disposable
PostgreSQL instance or project with
`pg_restore --exit-on-error --no-owner --no-acl --dbname=service=ir-restore ir-demo.dump`.
Compare the Alembic revision and controls using `deploy/verify-state.sql`
and sample the accepted financial totals. Repeat after material demo
changes and before schema changes.

Verify the public certificate, anonymous landing, gated workspace,
secure cookie and tenant denial on the assigned URL. Seed synthetic
records only. Complete the browser acceptance workflow, financial
regression and persistent-data check after a restart. Record the real
URL, quotas and cost evidence from both dashboards. The disposable CI
test exercises the Render image and verify-full TLS against a local
PostgreSQL fixture. Live provider verification requires authorized access.
