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

## Existing provider resources

The owner reports an existing `invisible-revenue` Render Free service
and persistent Neon Free project. Use these existing resources. Verify
both account plans and usage in their dashboards before accepting the
release. Enter secrets only in the provider's environment settings.

## Release configuration

The root `render.yaml` records the service configuration. Use
`phase10-deployment`, Docker, repository root, `./deploy/Dockerfile.render`,
`/healthz`, and auto-deploy off. Render supplies `PORT` with default
`10000`. Use the existing Neon database and role with a direct
(non-pooler) endpoint. Set the following in the Render dashboard.

- `APP_ORIGIN` to the exact assigned HTTPS URL with no trailing slash.
- `DATABASE_URL` to the direct Neon connection string, with driver
  `postgresql+psycopg://`, provider-escaped credentials, and query
  parameters `sslmode=verify-full`,
  `sslrootcert=/etc/ssl/certs/ca-certificates.crt` and
  `channel_binding=require`, once each. Paste the connection string as
  one line with no literal quotes or spaces.
- `IR_GATE_USER` to an invite username. Use
  `caddy hash-password` interactively to generate the bcrypt value
  for `IR_GATE_HASH`. Paste the hash as issued, including dollar
  signs. Share the plaintext gate passphrase only with demo invitees.

In Render, open **invisible-revenue → Manual Deploy → Deploy a
specific commit** and select the SHA whose **Phase 10 deployment**
workflow passed. Keep auto-deploy off. If startup fails, open the
deployment's **Logs** and read the first lines beginning
`Render startup:`. Correct the named setting before retrying. These
lines can be shared for diagnosis. Keep environment values, hashes
and credentials private.
[Render manual deployments](https://render.com/docs/deploys#deploying-a-specific-commit)

Alembic runs before the proxy opens, including after cold starts.
Render terminates HTTPS. Caddy exposes the landing, design reference
and read-only public demo. The demo uses a static snapshot generated
from fictional source files by the existing detection engine. Its
filters stay in the browser and demo paths reject mutation methods.
The private workspace and its API remain gated and proxy through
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
