# Phase 10 zero-cost hosting

> Superseded for active deployment by [the card-free release](CARD_FREE.md). The Oracle assessment is retained for history.
Provider terms checked on 2026-12-10. The selected candidate is one
Oracle Cloud Infrastructure (OCI) Always Free ARM VM in the tenancy's
home region, using the existing Caddy, Next.js, FastAPI and PostgreSQL
16 Compose stack. Its intended recurring charge is RM 0. Verify the
console estimate and live tenancy usage before certifying the cost.
No provider account, public hostname or hosted deployment has been
verified for this project.

## Oracle limits and deployment profile

| Item | Limit and selection |
| --- | --- |
| ARM compute | Oracle currently documents 1,500 A1 OCPU-hours and 9,000 GB-hours per month, equivalent to 2 OCPUs and 12 GB RAM. One 2 OCPU, 12 GB VM uses at most 1,488 OCPU-hours and 8,928 GB-hours in a 31-day month. Confirm this capacity is unused by other A1 instances in the tenancy. |
| Regions | Always Free compute must be created in the tenancy's home region. OCI lists Malaysia West 2 (Kulai, `ap-kulai-2`) and both Singapore regions. Region listing does not establish Free Tier signup availability or A1 inventory. Check the home region in the account and try its available domains if capacity is exhausted. |
| Disk | The allowance is 200 GB across home-region boot and block volumes, with five volume backups total. Start with a single 50 GB boot volume at the default performance setting. Keep PostgreSQL and Caddy on the existing named Docker volumes and retain the boot disk when replacing a VM. Monitor disk usage from image builds and backup files. |
| Network | Use one public IPv4 in a public subnet with an internet gateway. Confirm its zero-cost estimate in the selected tenancy. Permit inbound TCP 80 and 443 and restrict SSH to the approved administrator or deployment source. PostgreSQL and FastAPI retain their private networks. OCI lists the first 10 TB/month of outbound data from APAC as free. |
| ARM evidence | Registry manifests currently advertise `linux/arm64/v8` for `python:3.12-slim`, `node:22-alpine`, `postgres:16` and `caddy:2.10-alpine`. The frontend lockfile includes ARM64 musl packages for SWC and Sharp. Native image builds and acceptance tests are pending an ARM host. |
| Inactivity | OCI can reclaim instances when CPU at the 95th percentile, network usage and A1 memory usage are all below 20% over seven days. OCI also says accounts idle for 30 days may be suspended or terminated. There is no configured application-level idle spin-down on this VM. |
| Backups | Use the existing custom PostgreSQL dump and isolated restore drill. Keep an encrypted copy on approved off-host storage, such as owner-controlled storage at no additional charge. OCI lists 20 GB of combined Object Storage and 50,000 requests per month on Always Free-only accounts if using a private bucket as a second copy. Keep an independent copy for tenancy loss or suspension. |

Sources [Always Free resources](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm),
[region list](https://docs.oracle.com/en-us/iaas/Content/General/Concepts/regions.htm),
[network pricing](https://www.oracle.com/cloud/networking/pricing/),
and [Free Tier FAQ](https://www.oracle.com/cloud/free/faq/).

## Owner action needed for access

1. Reuse an eligible non-upgraded OCI tenancy or register through the
   [standard Oracle Free Tier signup](https://www.oracle.com/cloud/free/).
   Complete any identity and card verification directly with Oracle.
   Oracle says card checks may place a temporary authorization hold.
   Keep the tenancy on Free Tier and confirm the account can retain
   Always Free resources after any signup trial ends. Keep paid
   upgrades and trial-credit resources out of this deployment.
2. In **Compute → Instances → Create instance**, choose an Always
   Free-eligible ARM Linux image and an eligible
   `VM.Standard.A1.Flex` shape with 2 OCPUs, 12 GB RAM and a 50 GB boot
   disk. Check the overall estimate, other tenancy usage and the public
   IPv4 setting before creation. Select an available domain in the home
   region. If the shape has no capacity there, report the console
   result without upgrading.
3. In [Duck DNS](https://www.duckdns.org/), claim an available free
   hostname and set its IPv4 record to the VM's public address.
   Share the hostname and public IP. Keep the Duck DNS token in the
   provider account. If the VM receives a new IP, update the record.
   Leave `IR_TLS_DIRECTIVE` unset so Caddy can obtain a publicly
   trusted certificate with ACME on ports 80 or 443.
4. Authorize the synthetic demo exposure and grant restricted
   deployment access using the approved channel. A public SSH key may
   be installed on the VM. For the existing GitHub handoff, configure
   the protected `phase10-demo` environment as described in the
   [deployment runbook](README.md), with the verified host key and
   SSH credential stored in GitHub environment secrets. The release
   runner must be able to reach the restricted SSH endpoint. A
   permitted administrator session can perform the first release if
   the hosted runner has no approved network path. Share no passwords,
   payment details, DNS tokens or private keys in chat.

Sources [Duck DNS FAQ](https://www.duckdns.org/faqs.jsp) and
[Let's Encrypt challenge types](https://letsencrypt.org/docs/challenge-types/).

## Fallback if A1 is unavailable

The lowest-change reviewed fallback is the Next.js standalone service
and FastAPI as two Render Free services with Neon Free PostgreSQL, if
the account limits and acceptance tests permit it. Vercel Hobby is
another frontend option for eligible personal or noncommercial use.
Its free plan lists 100 GB of fast data transfer per month and can
require waiting 30 days after exceeding a feature limit. Either split
requires configuring a fixed external HTTPS API upstream, protecting it
against direct access, keeping the browser proxy same-origin, and
verifying secure cookies and server-side requests end-to-end. Measure
function limits and the existing import and report workload before
selecting Vercel.

Render Free has 750 instance-hours per workspace per month. Services
spin down after 15 minutes idle, take about a minute to wake, and have
ephemeral disks. Keeping a zero-cost account without a payment method
causes bandwidth overage to suspend services and build quota overage
to block new builds. Render can suspend services for high outbound
traffic, including external database use. Free Render PostgreSQL
expires after 30 days and is unsuitable for persistence here.

Neon Free currently lists 1 GB of PostgreSQL storage, 100 CU-hours
and 5 GB of public transfer per project per month, with a five-minute
idle suspend and up to six hours of restore history. Compute suspends
when its allowance runs out. Supabase Free is another persistent
option with 500 MB database storage and 5 GB egress, but projects
pause after one week of inactivity. Either database needs verified TLS,
an independent logical backup and restore, measured disk headroom, and
migration tests against the provider. Confirm actual eligibility and
limits before provisioning. No fallback has been enabled.

Sources [Vercel Hobby](https://vercel.com/docs/plans/hobby),
[Vercel terms](https://vercel.com/legal/terms),
[Render Free](https://render.com/docs/free),
[Neon plans](https://neon.com/docs/introduction/plans), and
[Supabase pricing](https://supabase.com/pricing).

## Closeout gate

After access is granted, verify native ARM image builds, the public
DNS and certificate, anonymous landing and gated access, secure
authentication and cross-tenant denial, and the accepted financial
regression. Verify PostgreSQL persistence across a restart, restore a
fresh off-host backup into a separate database, and run the live
browser acceptance suite with synthetic accounts and data. Record the
actual URL, tenancy usage and billing evidence, and remaining
availability limits before closing Phase 10.
