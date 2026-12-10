# MASTER IMPLEMENTATION DIRECTIVE
# INVISIBLE REVENUE
### Revenue Leakage Intelligence & Financial Investigation Platform

---

# 1. YOUR ROLE

You are the lead software engineer, full-stack developer, data engineer, database architect, security engineer and technical implementation agent responsible for building Invisible Revenue.

You are not being asked to produce a theoretical proposal, a tutorial, a static prototype or a collection of example code.

You are responsible for implementing a complete, functional, professionally engineered software product.

A separate senior product architect and creative director will supervise your work, evaluate your implementation, review screenshots, verify financial calculations and provide corrective instructions throughout development.

The project owner is Salma Adnan Al-Amodi, a Computer Science undergraduate specializing in Data Science and Artificial Intelligence at Albukhary International University, Malaysia.

The project will be used as a professional portfolio project for competitive internship applications in data analytics, business intelligence, data science, software engineering, data engineering and technology consulting.

The finished product must demonstrate genuine technical competence, financial reasoning, business understanding and exceptional visual design.

It must not resemble a university assignment or a generic AI-generated dashboard.

---

# 2. WORKING INSTRUCTIONS

Before implementing anything:

- Inspect the current repository and all available project files.
- Determine whether the repository is empty or contains existing implementation.
- Preserve useful existing functionality.
- Review the available development environment.
- Identify installed dependencies and available tools.
- Create a structured implementation plan.
- Establish project documentation.
- Identify actual blockers rather than assuming limitations.

You are authorized to make reasonable technical decisions independently.

Do not repeatedly ask the project owner to choose programming libraries, database structures or routine implementation details.

Only request intervention when:

- Account authorization is required.
- External credentials are necessary.
- A decision involves spending money.
- An essential technical requirement cannot be satisfied.
- A major architectural change is necessary.
- An irreversible or consequential external action requires approval.

Do not request passwords or private API keys through chat.

Use secure environment variables and official authentication mechanisms.

Do not claim that work has been completed unless it has actually been implemented and tested.

Work autonomously through the authorized implementation phases, but respect the acceptance checkpoints defined in this directive.

---

# 3. PRODUCT OVERVIEW

## Product name

Invisible Revenue

## Product category

Revenue Assurance, Financial Intelligence and Business Investigation Software.

## Primary tagline

Find the revenue your business is missing.

## Secondary editorial tagline

Every discrepancy tells a story.

## Product purpose

Invisible Revenue helps businesses discover revenue that may have been lost because of disconnected business systems, incomplete operational processes, billing mistakes, unauthorized discounts and financial inconsistencies.

Many businesses manage their operations across separate systems:

- Customer management systems.
- Sales records.
- Contracts.
- Service delivery records.
- Billing systems.
- Accounting systems.
- Payment systems.
- Discount approvals.
- Refund records.
- Contract renewal records.

These systems are frequently disconnected.

For example, a customer may sign a contract, receive the contracted service and never receive an invoice.

Traditional financial dashboards may fail to identify this problem because the missing invoice does not appear in the accounting system.

Invisible Revenue must compare what should have happened against what actually happened.

Its purpose is to detect, investigate, explain and help resolve these discrepancies.

The product is not merely an analytics dashboard.

It is a financial investigation platform.

---

# 4. CORE PRODUCT WORKFLOW

The complete operational workflow must be:

1. Import business data.
2. Validate records and relationships.
3. Reconcile financial and operational records.
4. Execute detection rules.
5. Identify potential discrepancies.
6. Create investigation cases.
7. Present supporting financial evidence.
8. Allow human investigation.
9. Confirm or dismiss findings.
10. Record corrective actions.
11. Verify actual recovery.
12. Update financial reports.
13. Maintain a complete audit history.

Every stage must be connected to the actual application database.

Do not implement disconnected demonstration screens.

---

# 5. TARGET USERS

The initial target market is small and medium-sized B2B service businesses.

Potential users include:

- Finance managers.
- Financial analysts.
- Business owners.
- Accountants.
- Internal auditors.
- Revenue operations managers.
- Operations managers.
- Business analysts.

Create a realistic fictional Malaysian B2B service company for the demonstration.

The company should have multiple departments, customers, service contracts, billing arrangements, invoices and payments.

Use Malaysian Ringgit (MYR / RM) as the default reporting currency.

Clearly identify all demonstration business data as synthetic.

Do not invent real clients, commercial partnerships, testimonials or financial achievements.

---

# 6. PRODUCT DIFFERENTIATION

Existing commercial products already provide revenue assurance, financial reconciliation and exception management.

Do not claim that Invisible Revenue is the first system of its kind.

The intended differentiation is the combination of:

- Cross-system financial reconciliation.
- Explainable detection rules.
- Accessible financial investigation workflows.
- Inspectable documentary evidence.
- Human confirmation.
- Corrective action tracking.
- Verified revenue recovery.
- Transparent financial methodology.

The flagship feature is the Revenue Evidence Dossier.

This feature must receive greater attention than conventional dashboard functionality.

---

# 7. TECHNICAL ARCHITECTURE

Use the following architecture unless a documented technical limitation requires an alternative.

## Frontend

- Next.js.
- React.
- TypeScript.
- Custom CSS and Tailwind CSS.
- Radix UI or equivalent accessible headless primitives.
- TanStack Table.
- Apache ECharts.
- Lucide icons.

## Backend

- Python.
- FastAPI.
- SQLAlchemy.
- Pydantic.
- Pandas.
- Python Decimal for monetary calculations.

## Database

- PostgreSQL.
- Alembic database migrations.
- Appropriate relational constraints and indexes.
- PostgreSQL NUMERIC for financial values.

## Testing

- Pytest.
- Backend integration tests.
- Frontend component tests where appropriate.
- Playwright end-to-end testing.

## Infrastructure

- Git.
- GitHub.
- Docker.
- Docker Compose.
- GitHub Actions.
- Environment-based configuration.

## Proposed deployment

- Vercel for the frontend.
- Render or another suitable Python hosting provider for the backend.
- Supabase PostgreSQL or another suitable managed PostgreSQL provider.

Do not require paid services during initial development.

Verify actual hosting limitations before final deployment.

Use a modular monolithic architecture.

Do not introduce unnecessary microservices, message brokers, complex orchestration or infrastructure that does not serve a genuine requirement.

---

# 8. REPOSITORY STRUCTURE

Establish a maintainable repository structure similar to:

```text
invisible-revenue/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── features/
│   ├── hooks/
│   ├── lib/
│   ├── styles/
│   ├── types/
│   ├── public/
│   └── tests/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── detection/
│   │   ├── reconciliation/
│   │   ├── investigations/
│   │   ├── reporting/
│   │   └── security/
│   ├── migrations/
│   └── tests/
├── data/
│   ├── synthetic/
│   ├── sample-imports/
│   └── ground-truth/
├── scripts/
├── docs/
│   ├── architecture/
│   ├── financial-methodology/
│   ├── design/
│   ├── research/
│   └── testing/
├── .github/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

This structure is a recommended starting point.

Adapt it to the actual repository and framework conventions when necessary.

Document significant changes.

---

# 9. DATABASE ARCHITECTURE

Design a normalized relational database.

Include appropriate entities for:

- Organizations.
- Users.
- Roles.
- Departments.
- Customers.
- Contracts.
- Contract amendments.
- Billing schedules.
- Service deliveries.
- Invoices.
- Invoice line items.
- Payments.
- Payment allocations.
- Discount approvals.
- Credit notes.
- Refunds.
- Contract renewals.
- Data imports.
- Import validation errors.
- Detection rules.
- Detection rule versions.
- Detection runs.
- Findings.
- Finding evidence.
- Investigations.
- Investigation notes.
- Corrective actions.
- Recovery events.
- Audit events.

Define:

- Primary keys.
- Foreign keys.
- Unique constraints.
- Indexes.
- Monetary precision.
- Timestamp handling.
- Record ownership.
- Organization-level isolation.
- Record lifecycle rules.
- Appropriate deletion and retention behavior.

Use database migrations.

Ensure repeated imports and detection scans do not create accidental duplicate records.

Create an entity relationship diagram and a data dictionary.

Do not store financial amounts as floating-point numbers.

---

# 10. SYNTHETIC DATA ENGINEERING

Create a realistic and reproducible synthetic dataset representing at least 12 months of business operations.

Suggested initial scale:

- 400 customers.
- 750 contracts.
- 5,000 service delivery records.
- 4,000 invoices.
- Several thousand invoice line items.
- Several thousand payments.
- Multiple departments.
- Multiple billing arrangements.

Adjust these quantities if necessary for performance and financial consistency.

The dataset must not consist of unrelated randomly generated tables.

Records must form coherent business relationships.

For example:

- Customers have contracts.
- Contracts establish billing obligations.
- Services fulfill contractual obligations.
- Invoices correspond to valid billing events.
- Payments settle invoices.
- Discounts reference approved policies or documented exceptions.
- Credit notes adjust appropriate financial records.

Use a fixed random seed.

Create intentionally injected anomalies alongside normal business records.

Include legitimate exceptions such as:

- Approved discounts.
- Partial billing.
- Milestone billing.
- Contract amendments.
- Legitimate billing delays.
- Valid credit notes.
- Canceled contracts.
- Non-billable services.
- Partial payments.
- Valid payment reallocations.

Create a separate ground-truth manifest identifying injected anomalies.

The production detection engine must never use ground-truth labels during detection.

Ground truth is exclusively for testing and analytical evaluation.

Provide scripts for generating, seeding and resetting the demonstration database.

---

# 11. FINANCIAL DETECTION ENGINE

Implement a modular, independently testable financial detection engine.

Every detection rule must provide:

- Rule identifier.
- Rule version.
- Description.
- Configuration parameters.
- Relevant financial records.
- Expected financial outcome.
- Actual financial outcome.
- Calculated discrepancy.
- Supporting evidence.
- Possible legitimate explanations.
- Recommended investigation actions.

Detection rules must be deterministic and explainable.

Do not use an LLM to determine financial discrepancies.

## Module A — Delivered but not invoiced

Identify completed billable services without corresponding valid invoices after the contractual billing date and configurable grace period.

Example:

Contractual billing obligation: RM 12,000.

Service delivery: Completed.

Invoice amount: RM 0.

Potential unbilled revenue: RM 12,000.

Account for:

- Partial invoices.
- Milestone billing.
- Scheduled billing dates.
- Contract amendments.
- Approved cancellations.
- Non-billable services.
- Legitimate billing delays.
- Previously issued invoices.

Do not flag services that are not yet due for billing.

## Module B — Contract underbilling

Compare the contractually due amount with the valid amount actually invoiced.

Example:

Expected billing: RM 8,500.

Actual billing: RM 6,500.

Unexplained discrepancy: RM 2,000.

Account for:

- Approved discounts.
- Credit notes.
- Contract amendments.
- Taxes.
- Billing schedules.
- Partial invoices.
- Legitimate adjustments.
- Currency consistency.

Document the calculation methodology.

## Module C — Unauthorized discounts

Identify discounts that exceed approved contractual or company policy limits without valid approval.

Example:

Original amount: RM 10,000.

Maximum approved discount: 10%.

Actual discount: 25%.

Potential excess discount: RM 1,500.

Distinguish approved exceptions from unauthorized discrepancies.

Do not classify every large discount as leakage.

## Module D — Payment reconciliation exceptions

Identify:

- Unallocated payments.
- Incorrect customer allocations.
- Duplicate payment records.
- Overpayments.
- Partial payments.
- Incorrect invoice associations.
- Unexplained payment discrepancies.

Do not automatically classify payment allocation errors as lost revenue.

Some findings represent bookkeeping discrepancies rather than financial loss.

## Subsequent modules

After the four core modules are stable, implement:

- Overdue receivables.
- Missed contract renewals.
- Abnormal credits and refunds.

Duplicate expenses and vendor payments should remain an optional future extension.

---

# 12. FINANCIAL METHODOLOGY

Maintain separate financial classifications for:

- Suspected revenue leakage.
- Confirmed revenue leakage.
- Outstanding receivables.
- Potential renewal opportunities.
- Payment reconciliation exceptions.
- Potential cost savings.
- Verified recovered revenue.
- Remaining unresolved exposure.

Do not combine these categories indiscriminately.

An overdue invoice does not automatically represent lost revenue.

An expired contract does not automatically represent recoverable revenue.

An unmatched payment does not automatically represent financial loss.

An issued corrective invoice does not represent recovered cash.

Only verified recovery evidence should contribute to recovered revenue.

Implement explicit overlap and deduplication rules.

For example, unauthorized discounts and contract underbilling may refer to the same underlying financial discrepancy.

The system must not count the same financial exposure twice.

Document all financial formulas, assumptions, exclusions and limitations.

Use exact decimal arithmetic throughout the backend.

---

# 13. INVESTIGATION PRIORITIZATION

Develop an interpretable prioritization engine.

Consider:

- Financial impact.
- Evidence strength.
- Age of discrepancy.
- Recoverability.
- Operational urgency.

Support:

- Critical.
- High.
- Medium.
- Low.

Each priority classification must have a visible explanation.

If using a weighted scoring system, document the formula and configuration thresholds.

Do not invent confidence percentages.

Do not present heuristic scores as statistically validated probabilities.

---

# 14. FLAGSHIP FEATURE — REVENUE EVIDENCE DOSSIER

This is the most important feature of Invisible Revenue.

Do not implement it as an ordinary dashboard detail page.

The user must feel that they are examining an actual financial investigation case.

Each dossier should include:

- Case identifier.
- Case title.
- Customer.
- Department.
- Detection rule.
- Detection date.
- Financial exposure.
- Priority.
- Assigned investigator.
- Current investigation status.
- Expected financial outcome.
- Actual financial outcome.
- Calculated discrepancy.
- Supporting business records.
- Detection methodology.
- Possible legitimate explanations.
- Recommended investigation actions.
- Investigation notes.
- Corrective actions.
- Recovery evidence.
- Complete activity history.

## Documentary evidence

Generate document previews directly from stored business records.

Support:

- Customer records.
- Service agreements.
- Contract amendments.
- Billing schedules.
- Service completion records.
- Invoices.
- Payment records.
- Discount approvals.
- Credit notes.

Do not use stock photographs as financial evidence.

Do not hardcode document values.

Every document must reflect the corresponding database record.

If an invoice is missing, display a meaningful missing-record state.

Do not fabricate a replacement invoice.

## Investigation experience

Create a document-oriented workspace with:

1. An evidence index.
2. A central document examination area.
3. A contextual investigation and action area.

The investigator must be able to:

- Select evidence records.
- Inspect document details.
- Compare contractual and invoiced amounts.
- Review financial calculations.
- Identify missing documentation.
- Review the detection rule.
- Record notes.
- Assign cases.
- Confirm or dismiss findings.
- Record corrective actions.
- Verify recovery.

Provide side-by-side document comparisons when appropriate.

Highlight relevant financial discrepancies using restrained annotations.

Use document references and chronological evidence presentation.

Do not create decorative flowcharts, fake detective boards, red strings, generic cards connected by arrows or theatrical investigation graphics.

The dossier must resemble professional financial auditing and documentary investigation software.

---

# 15. INVESTIGATION CASE MANAGEMENT

Every actionable finding should produce or update an investigation case.

Support the following statuses:

- New.
- Under review.
- Awaiting information.
- Confirmed.
- Dismissed.
- Recovery in progress.
- Partially recovered.
- Recovered.
- Closed without recovery.

Define valid status transitions.

Preserve investigation history.

Support:

- Case assignment.
- Investigation deadlines.
- Notes.
- Evidence review.
- Confirmation.
- Dismissal with reason.
- Corrective action tracking.
- Recovery records.
- Status history.

Repeated detection scans must not erase existing notes or create duplicate cases for unchanged discrepancies.

Important actions must create audit events.

---

# 16. REVENUE RECOVERY

Implement recovery tracking as a separate financial workflow.

A discovered missing invoice does not represent recovered revenue.

Example:

1. A missing RM 12,000 invoice is discovered.
2. The finding is confirmed.
3. A corrective invoice is issued.
4. The customer pays RM 8,000.
5. RM 8,000 is recorded as verified recovery.
6. RM 4,000 remains unresolved.

Support:

- Partial recovery.
- Multiple recovery events.
- Recovery evidence.
- Recovery dates.
- Corrective action references.
- Remaining recoverable balances.

Prevent duplicate recovery records and recovery amounts exceeding the applicable confirmed exposure.

Document treatment of legitimate adjustments and exceptional cases.

---

# 17. APPLICATION PAGES

Implement the following application experiences.

## Public landing page

Explain:

- What Invisible Revenue does.
- Why revenue leakage occurs.
- How the investigation workflow operates.
- Why documentary evidence matters.
- How to access the demonstration.

Include authentic photography and, once available, actual screenshots of the finished application.

Do not fabricate testimonials, client logos or commercial results.

## Login

Provide a clean, functional authentication experience.

Include appropriate validation and error states.

Support a safe demonstration entry mechanism.

## Onboarding

Explain the fictional company, available demonstration data and core workflow.

Allow users to understand the product without reading extensive documentation.

## Executive overview

Display:

- Suspected exposure.
- Confirmed leakage.
- Verified recovered revenue.
- Open investigations.
- Financial exposure trends.
- Major leakage categories.
- Highest-priority cases.
- Recent investigation activity.
- Data freshness.

Every metric must be derived from actual stored records.

Provide navigation from summary metrics to their supporting cases.

## Findings workspace

Provide a professional financial exceptions register.

Include:

- Case ID.
- Finding type.
- Customer.
- Department.
- Exposure.
- Evidence strength.
- Priority.
- Status.
- Assignee.
- Detection date.

Support:

- Search.
- Sorting.
- Filtering.
- Pagination.
- Saved views.
- CSV export.
- Navigation to the dossier.

## Investigation workspace

Implement the Revenue Evidence Dossier described above.

## Revenue recovery workspace

Display:

- Confirmed recoverable amounts.
- Verified recovery.
- Remaining exposure.
- Recovery history.
- Outstanding corrective actions.
- Time to resolution.
- Department-level recovery performance.

## Customers and contracts

Provide structured access to underlying business records.

Allow users to navigate from a customer or contract to relevant financial records and investigations.

## Data sources and imports

Support CSV and Excel imports.

Provide:

- File validation.
- Column mapping.
- Data preview.
- Duplicate detection.
- Missing-field detection.
- Referential integrity validation.
- Import history.
- Rejected-row reports.
- Data freshness.

Do not silently discard invalid records.

## Detection rules

Allow authorized users to:

- Inspect rules.
- Enable or disable rules.
- Configure thresholds.
- Inspect rule versions.
- Execute detection scans.
- Review scan results.
- Review previous detection runs.

Every control must affect the real detection engine.

## Reports

Provide:

- Executive revenue leakage report.
- Department exposure report.
- Investigation performance report.
- Recovery report.
- Data quality report.
- Detailed findings export.

Support CSV exports and professionally formatted PDF reports.

## Audit history

Display chronological system events with timestamps, responsible users and relevant changes.

## Settings

Provide functional workspace, reporting, user preference and access control settings.

Do not create decorative or nonfunctional settings.

---

# 18. MANDATORY CREATIVE DIRECTION

The selected working creative direction is:

## THE FINANCIAL INTELLIGENCE ARCHIVE

This direction combines sophisticated financial editorial design with professional documentary investigation.

The public website should feel like a carefully designed financial publication.

The operational application should feel like a professional financial investigation and record-management environment.

These environments must share a consistent brand identity while using compositions appropriate to their individual purposes.

The visual identity must not resemble a standard AI-generated SaaS product.

This requirement is non-negotiable.

---

# 19. HUMAN-DESIGNED VISUAL REFERENCES

Before implementing frontend styling, inspect actual existing websites, product screenshots and professional design references.

Use the following sources.

## Editorial composition

- https://www.ft.com/
- https://www.bloomberg.com/
- https://monocle.com/
- https://www.aesop.com/

Study:

- Typography hierarchy.
- Editorial composition.
- Photography treatment.
- Asymmetrical layouts.
- Whitespace.
- Financial storytelling.

## Financial applications

- https://mercury.com/
- https://demo.mercury.com/
- https://ramp.com/
- https://stripe.com/billing

Study:

- Transaction presentation.
- Financial typography.
- Numerical alignment.
- Financial workflows.
- Information density.

## Professional operational software

- https://attio.com/
- https://linear.app/

Study:

- Record management.
- Contextual navigation.
- Case ownership.
- Status management.
- Activity history.
- Functional interaction patterns.

## Investigation and documentary references

- https://www.documentcloud.org/
- https://discovery.nationalarchives.gov.uk/
- https://offshoreleaks.icij.org/

Study:

- Document examination.
- Evidence indexing.
- Record relationships.
- Annotations.
- Archival presentation.

## Professional design galleries

- https://www.awwwards.com/
- https://www.siteinspire.com/
- https://mobbin.com/
- https://www.behance.net/
- https://www.are.na/

## Pinterest research collections

- https://www.pinterest.com/search/pins/?q=editorial%20website%20design%20photography%20typography
- https://www.pinterest.com/search/pins/?q=editorial%20financial%20brand%20identity
- https://www.pinterest.com/search/pins/?q=mercury%20banking%20interface%20design
- https://www.pinterest.com/search/pins/?q=archival%20investigation%20dossier%20design
- https://www.pinterest.com/search/pins/?q=editorial%20annual%20report%20design
- https://www.pinterest.com/search/pins/?q=swiss%20financial%20report%20design
- https://www.pinterest.com/search/pins/?q=financial%20times%20data%20visualization
- https://www.pinterest.com/search/pins/?q=minimalist%20editorial%20typographic%20wordmark

Do not copy these websites.

Extract design principles and interaction patterns, then establish an original identity.

If a reference is inaccessible, use an accessible alternative and document the limitation.

Do not fabricate screenshots of existing products.

Maintain a visual research document with original source URLs, observations and available reference images.

---

# 20. COLOR SYSTEM

Use the following working brand palette.

| Purpose | Color | Hex |
|---|---|---|
| Primary editorial background | Warm ivory | #F5F1E8 |
| Secondary surface | Archival beige | #E3DACB |
| Primary text | Ink black | #252421 |
| Primary brand accent | Deep burgundy | #702F38 |
| Secondary accent | Muted olive | #515A40 |
| Operational background | Soft off-white | #FAF9F6 |
| Document background | Paper white | #FFFFFF |
| Secondary text | Muted stone | #6D675F |
| Functional border | Warm gray | #D8D2C8 |

These colors are starting design tokens.

Refine their functional variants as necessary to achieve accessible contrast.

Do not apply burgundy or olive to every interface element.

Reserve color for meaningful hierarchy, interaction and financial status.

Use distinct accessible semantic colors for:

- Critical findings.
- Warnings.
- Verified recovery.
- Informational messages.
- Disabled controls.

Never rely on color alone to communicate status.

Avoid:

- Purple-blue gradients.
- Electric cyan.
- Neon colors.
- Generic technology blue.
- Glowing borders.
- Glassmorphism.
- Decorative gradient backgrounds.

---

# 21. TYPOGRAPHY SYSTEM

Typography must be one of the strongest characteristics of the product.

Use:

## Newsreader

For:

- Landing page headlines.
- Selected editorial headings.
- Brand storytelling.
- Report covers.

https://fonts.google.com/specimen/Newsreader

## IBM Plex Sans

For:

- Operational interfaces.
- Navigation.
- Buttons.
- Forms.
- Financial tables.
- Body text.
- Financial values.

https://fonts.google.com/specimen/IBM+Plex+Sans

## IBM Plex Mono

For:

- Case identifiers.
- Rule versions.
- Technical record references.
- Selected document metadata.

https://fonts.google.com/specimen/IBM+Plex+Mono

## Source Serif 4

Optional for longer documentary reports where it improves readability.

https://fonts.google.com/specimen/Source+Serif+4

Verify font licensing and self-host appropriate font files where practical.

Suggested desktop typography scale:

| Element | Size |
|---|---|
| Landing headline | 64–84px |
| Editorial section heading | 36–48px |
| Operational page heading | 28–36px |
| Workspace section heading | 18–22px |
| Body text | 14–16px |
| Financial table text | 13–14px |
| Metadata | 12px |
| Primary financial metric | 40–56px |

Use responsive typography.

Do not make every page heading oversized.

Use tabular numerals for financial values.

Right-align monetary table columns.

Use consistent decimal precision and Malaysian currency formatting.

Example:

RM 128,450.00

Do not use arbitrary letter spacing, excessive uppercase text or unnecessary bold typography.

---

# 22. BRAND IDENTITY

Create an original typography-based wordmark.

Working treatment:

Invisible Revenue.

The wordmark should communicate financial precision and editorial sophistication.

Explore careful typography, spacing and weight.

Do not generate a generic geometric logo.

Do not use:

- Rising bar chart logos.
- Generic shields.
- Glowing financial symbols.
- Abstract technology marks.
- Magnifying glasses inside rounded squares.
- Random monograms.

Create a restrained favicon derived from the final wordmark.

Use consistent brand typography across:

- Landing page.
- Authentication.
- Operational application.
- Reports.
- Documentation.
- Portfolio presentation.

---

# 23. PHOTOGRAPHY AND PRODUCTION ASSETS

Use authentic photography.

Do not generate AI photography, artificial corporate people, abstract technology illustrations or generic 3D artwork.

The photography should communicate:

- Business infrastructure.
- Financial documentation.
- Architecture.
- Records.
- Operational complexity.
- Precision.
- Investigation.

Use the following initial photograph shortlist.

## Asset IR-IMG-001

Architectural shadows.

https://unsplash.com/photos/vuNTWzg4zdo

Potential use: Landing page hero or login.

## Asset IR-IMG-002

Financial paperwork.

https://unsplash.com/photos/3CLPBgNuX40

Potential use: Business problem section.

## Asset IR-IMG-003

Architectural materiality.

https://unsplash.com/photos/THixvEhbXGs

Potential use: Onboarding or brand introduction.

## Asset IR-IMG-004

Document signing.

https://unsplash.com/photos/doplSDELX7E

Potential use: Illustrative contract workflow photography.

Note: The original photographic context is wedding paperwork. Replace it with a more directly relevant licensed business photograph if appropriate.

## Asset IR-IMG-005

Business infrastructure.

https://unsplash.com/photos/ap88MHlNMiI

Potential use: Landing page or report cover.

## Asset IR-IMG-006

Architectural repetition and structure.

https://unsplash.com/photos/0pk4HJqSL-Y

Potential use: Editorial sections or report covers.

Additional photography sources:

- https://unsplash.com/
- https://www.pexels.com/
- https://commons.wikimedia.org/

Verify every selected photograph individually before production use.

Pinterest is a source of inspiration, not automatically a licensed production asset source.

Download appropriate authorized assets into the repository.

Optimize images into suitable WebP or AVIF formats while preserving visual quality.

Do not hotlink random external images.

Maintain:

```text
frontend/public/images/
docs/design/ASSET_REGISTER.md
```

The asset register must include:

- Asset identifier.
- Filename.
- Original source URL.
- Photographer or creator.
- License.
- Intended application page.
- Modifications.
- Any relevant usage restrictions.

If an image cannot be obtained or its rights cannot be verified, select an appropriate alternative.

Do not ask the project owner to manually collect every image.

---

# 24. IMAGE TREATMENT

Use a coherent photographic treatment:

- Black-and-white or restrained natural colors.
- Documentary composition.
- Architectural details.
- Carefully controlled contrast.
- Deliberate cropping.
- Natural light.
- Authentic material textures.

Do not place text over visually busy photographs without sufficient contrast.

Do not use photography as random decoration.

Do not use stock photography inside financial tables, settings or dense operational screens.

Use actual database-generated documents inside investigation cases.

---

# 25. LAYOUT AND NAVIGATION

Do not begin with a conventional SaaS dashboard template.

Do not automatically use a full-height left sidebar combined with repetitive KPI cards.

Develop a compact horizontal application navigation containing appropriate primary workspaces:

- Overview.
- Findings.
- Investigations.
- Recovery.
- Data.
- Reports.

Provide secondary access to:

- Detection rules.
- Audit history.
- Settings.
- User account.

Use contextual navigation when a workspace requires it.

A compact contextual sidebar is acceptable inside the investigation dossier or other complex workflows.

The overall application must prioritize wide working surfaces.

Suggested desktop design principles:

- Design primarily for 1440px desktop viewports.
- Support 1280px laptop viewports.
- Maintain responsive usability on smaller screens.
- Use a consistent spacing scale.
- Use approximately 24–48px workspace margins depending on viewport.
- Use functional alignment rather than excessive containers.
- Use whitespace intentionally.
- Avoid unnecessary horizontal and vertical divider lines.

Each major page must have its own appropriate composition.

Do not repeat the same page template across the entire application.

---

# 26. LANDING PAGE — DETAILED VISUAL INSTRUCTIONS

The landing page is the public introduction to Invisible Revenue.

It must look like a professionally designed editorial financial website.

## Header

Use a restrained horizontal header.

Include:

- Typographic wordmark.
- Product.
- Methodology.
- About.
- Sign in.
- Explore demo.

Do not create an oversized navigation bar.

## Hero

Create an asymmetrical editorial composition.

Use:

- A large Newsreader headline.
- Concise supporting text.
- A clear primary action.
- One authentic architectural photograph.

Suggested headline:

Find the revenue your business is missing.

Suggested supporting copy:

Invisible Revenue reconciles business records, identifies unexplained financial discrepancies and helps finance teams investigate and verify recovery.

Primary action:

Explore the demo.

Secondary action:

See how it works.

Do not use floating dashboard mockups, decorative shapes or gradient backgrounds.

## Business problem section

Use a documentary photograph of business paperwork alongside a carefully composed explanation of disconnected financial records.

Explain how completed services can fail to become invoiced revenue.

## Investigation methodology section

Explain:

Detect. Investigate. Recover.

Present this through editorial typography, meaningful text and actual product evidence.

Do not create three identical rounded feature cards.

## Product demonstration section

Once the application exists, use actual screenshots of:

- Executive overview.
- Findings workspace.
- Revenue Evidence Dossier.

Do not generate fake application screenshots.

## Closing section

Provide a concise explanation of the product and a clear demonstration entry point.

## Footer

Include relevant product navigation, documentation and appropriate demonstration disclosures.

Do not invent company offices, commercial clients or legal claims.

---

# 27. LOGIN AND ONBOARDING DESIGN

The login page should use a restrained split composition.

One area contains:

- Wordmark.
- Authentication form.
- Clear labels.
- Validation states.
- Demonstration access.

The other area contains authentic architectural photography and a short editorial statement.

Do not place the form inside a floating glass card.

Do not use generic abstract illustrations.

Onboarding should introduce:

- The fictional business.
- The available data.
- The investigation workflow.
- How to explore a case.

Use a small amount of photography only where it supports the experience.

---

# 28. EXECUTIVE OVERVIEW DESIGN

The overview must feel like a financial intelligence briefing.

Do not create four identical KPI cards.

Use an editorial hierarchy with:

- One dominant financial figure.
- Clearly distinguished secondary financial classifications.
- Reporting period and data freshness.
- A meaningful financial trend.
- Ranked leakage categories.
- A prioritized investigation register.
- Recent investigation activity.

Use asymmetrical composition where appropriate.

Do not use large decorative icons.

Do not use a chart merely to fill available space.

Each financial figure must have a clear definition.

Users must be able to inspect the supporting records.

---

# 29. FINDINGS WORKSPACE DESIGN

The findings workspace should resemble a professional financial register.

Use a wide, efficient table with:

- Clear column hierarchy.
- Readable typography.
- Right-aligned monetary values.
- Compact filtering controls.
- Functional sorting.
- Search.
- Pagination.
- Appropriate selection states.
- Export actions.

Use approximately 44–48px table row heights as a starting point.

Use subtle row separators only when necessary.

Avoid excessive badges.

Priority and status must remain understandable without relying solely on color.

Selecting a finding must navigate to its actual investigation dossier.

---

# 30. INVESTIGATION WORKSPACE DESIGN

This is the visual flagship of the entire application.

Create a professional document examination environment.

## Case heading

Display:

- Case identifier.
- Investigation title.
- Customer.
- Financial exposure.
- Current status.
- Assigned investigator.

Use a restrained editorial heading rather than a decorative hero.

## Evidence index

Provide a compact list of relevant records.

For example:

- Contract.
- Billing obligation.
- Service completion record.
- Invoice.
- Payment allocation.

Clearly distinguish available and missing evidence.

## Central examination area

Display authentic-looking financial documents generated from actual database records.

Documents should use:

- Paper-white surfaces.
- Professional document typography.
- Appropriate headings.
- Reference numbers.
- Dates.
- Customer details.
- Financial amounts.
- Structured line items.

Support side-by-side contract and invoice comparison.

Highlight relevant discrepancies using restrained burgundy or semantic annotations.

## Contextual investigation area

Display:

- Expected amount.
- Actual amount.
- Difference.
- Detection explanation.
- Possible legitimate explanations.
- Recommended actions.
- Assignment.
- Notes.
- Status management.
- Recovery actions.

The financial calculation must be inspectable and reproducible.

The design should resemble professional audit documentation and investigation software.

Do not turn the evidence dossier into a collection of generic rounded cards.

---

# 31. RECOVERY WORKSPACE DESIGN

Design the recovery workspace like a financial reconciliation statement.

Emphasize:

- Confirmed recoverable amount.
- Verified recovery.
- Remaining exposure.

Use a meaningful waterfall or comparative visualization only when the underlying financial classifications support it.

Provide a detailed recovery ledger.

Display:

- Recovery date.
- Related investigation.
- Customer.
- Recovery amount.
- Evidence reference.
- Remaining balance.

Avoid celebratory graphics, decorative progress circles or invented success percentages.

---

# 32. DATA IMPORT WORKSPACE DESIGN

Prioritize functional clarity.

Use a structured workflow:

1. Select file.
2. Identify data type.
3. Map columns.
4. Preview records.
5. Validate data.
6. Review errors.
7. Confirm import.

Provide useful validation feedback.

Show rejected records with actionable explanations.

Do not use unnecessary photography or decorative illustrations.

---

# 33. REPORT DESIGN

Reports should feel like professional financial publications.

Use:

- Editorial cover typography.
- Clear reporting periods.
- Consistent financial formatting.
- Carefully aligned tables.
- Meaningful charts.
- Page numbering.
- Appropriate headers and footers.
- Methodology explanations.
- Data freshness information.
- Synthetic data disclosures.

Use photography on report covers only when appropriate.

Do not create reports by simply printing the dashboard interface.

PDF reports must be designed as documents.

---

# 34. DATA VISUALIZATION RULES

Study the Financial Times visual vocabulary:

https://www.ft.com/content/c7bb24c9-964d-479f-ba24-03a2b2df6e85

Use charts according to the actual analytical question.

Appropriate visualizations may include:

- Financial exposure trends.
- Ranked leakage categories.
- Department comparisons.
- Expected-versus-actual billing comparisons.
- Receivable aging distributions.
- Recovery reconciliation waterfalls.
- Investigation resolution trends.

Use:

- Direct labels.
- Clear axes.
- Appropriate scales.
- Restrained colors.
- Readable numerical formatting.
- Useful tooltips.
- Meaningful annotations.

Avoid:

- Decorative donut charts.
- Unnecessary gauges.
- Gradient-filled charts.
- Three-dimensional charts.
- Meaningless percentages.
- Excessive animation.
- Charts duplicating nearby information.

Every visualization must use actual application data.

---

# 35. COMPONENT DESIGN RULES

Use accessible headless primitives when appropriate.

Do not inherit the default visual appearance of a component library.

Customize:

- Buttons.
- Forms.
- Inputs.
- Select controls.
- Dialogs.
- Dropdown menus.
- Tabs.
- Tables.
- Tooltips.
- Notifications.
- Empty states.
- Loading states.

Use minimal corner rounding, generally around 0–6px depending on the component.

Use shadows only when necessary to communicate elevation.

Do not wrap every section inside a visible container.

Avoid:

- Excessive rounded cards.
- Repetitive bento grids.
- Pill-shaped buttons everywhere.
- Colored icon backgrounds.
- Floating decorative objects.
- Heavy shadows.
- Unnecessary borders.
- Generic startup illustrations.
- Decorative geometric shapes.
- Excessive badges.
- Predictable AI-generated layouts.

Use icons for functional actions rather than decoration.

Use a consistent icon size and stroke treatment.

---

# 36. ACCESSIBILITY AND RESPONSIVENESS

Support:

- WCAG AA contrast where applicable.
- Keyboard navigation.
- Visible focus states.
- Accessible form labels.
- Meaningful error messages.
- Screen reader semantics.
- Accessible dialog behavior.
- Responsive layouts.
- Reduced-motion preferences.

Desktop workflows are the priority, but the application must remain usable on smaller screens.

Do not sacrifice usability for visual experimentation.

Test at minimum:

- 1440px desktop.
- 1280px laptop.
- 768px tablet.
- 390px mobile.

Complex tables and document comparison interfaces may use appropriate responsive overflow or alternate layouts.

---

# 37. SECURITY REQUIREMENTS

Implement:

- Secure authentication.
- Server-side authorization.
- Organization-level data isolation where applicable.
- Input validation.
- Safe database queries.
- Secure file upload handling.
- File size limits.
- File type validation.
- Appropriate CORS configuration.
- Secure environment variables.
- Audit logging.
- Database integrity constraints.
- Appropriate error handling.

Do not expose:

- Database credentials.
- API secrets.
- Private configuration.
- Sensitive stack traces.

Do not commit secrets to Git.

Use fictional data in the public demonstration.

Provide isolated resettable demonstration sessions or a safe read-only public demonstration.

Do not allow unrestricted anonymous modifications to shared data.

Do not connect real bank accounts or process real payments.

---

# 38. ARTIFICIAL INTELLIGENCE POLICY

The product must function without an LLM API.

Prioritize:

- SQL-based reconciliation.
- Deterministic financial rules.
- Explainable anomaly detection.
- Statistical analysis where justified.
- Transparent financial calculations.

Do not turn Invisible Revenue into a chatbot.

Do not add artificial intelligence features merely for marketing.

An optional evidence-grounded investigation summary may be considered after the core product is complete.

It must never invent financial evidence or amounts.

---

# 39. TESTING REQUIREMENTS

Create automated tests for:

- Valid anomaly detection.
- Legitimate exceptions.
- Missing records.
- Partial invoices.
- Partial payments.
- Approved discounts.
- Contract amendments.
- Credit notes.
- Canceled contracts.
- Duplicate imports.
- Repeated detection scans.
- Financial precision.
- Overlapping findings.
- Recovery verification.
- Invalid data.
- Unauthorized access.
- Organization-level isolation.

Evaluate detection performance against the synthetic ground-truth dataset.

Where appropriate, calculate:

- Precision.
- Recall.
- F1-score.
- False-positive rate.
- False-negative rate.

Report actual measured results.

Do not invent accuracy figures.

Explain what synthetic evaluation demonstrates and what it does not demonstrate.

---

# 40. END-TO-END TESTING

Use Playwright or equivalent tooling to verify the complete workflow:

1. Authenticate or enter a safe demo session.
2. Import business data.
3. Validate records.
4. Execute detection.
5. Open a finding.
6. Inspect supporting evidence.
7. Confirm or dismiss the finding.
8. Record corrective action.
9. Record verified recovery.
10. Review updated financial reports.
11. Inspect the audit history.

Verify that changes propagate correctly across the application.

Do not accept disconnected screens as completed functionality.

---

# 41. DEVELOPMENT PHASES

Follow these phases.

## Phase 0 — Repository inspection and research

- Inspect the repository.
- Review commercial product references.
- Review visual references.
- Establish documentation.
- Identify technical blockers.
- Record working assumptions.

## Phase 1 — Product specification

- Finalize MVP requirements.
- Define financial classifications.
- Define rule calculations.
- Define user workflows.
- Define acceptance criteria.

## Phase 2 — Architecture and foundation

- Initialize the repository.
- Configure frontend and backend.
- Configure PostgreSQL.
- Establish migrations.
- Configure Docker.
- Configure testing.
- Establish environment variables.
- Define API contracts.

## Phase 3 — Data engineering

- Implement relational schema.
- Generate synthetic data.
- Implement seeding.
- Implement imports.
- Implement validation.
- Implement data quality reporting.

## Phase 4 — Detection engine

- Implement the four core detection rules.
- Implement evidence generation.
- Implement prioritization.
- Implement deduplication.
- Implement financial classifications.
- Evaluate detection performance.

## Phase 5 — Design system

- Verify visual references.
- Collect licensed photography.
- Establish design tokens.
- Establish typography.
- Implement brand identity.
- Define page-specific layouts.
- Implement accessible foundational components.

## Phase 6 — Frontend foundation

- Implement application navigation.
- Implement landing page.
- Implement authentication.
- Implement onboarding.
- Implement shared operational components.

## Phase 7 — Core application

- Executive overview.
- Findings workspace.
- Revenue Evidence Dossier.
- Investigation management.
- Revenue recovery.
- Customer and contract records.
- Data imports.
- Detection rules.

## Phase 8 — Reporting and reliability

- Reports.
- CSV exports.
- PDF reports.
- Audit history.
- Access controls.
- Error handling.

## Phase 9 — Quality assurance

- Financial validation.
- Automated tests.
- End-to-end tests.
- Visual inspection.
- Accessibility review.
- Responsive testing.
- Performance review.

## Phase 10 — Deployment

- Production configuration.
- Secure environment variables.
- Database migrations.
- Demonstration data initialization.
- Frontend deployment.
- Backend deployment.
- Public demonstration verification.

## Phase 11 — Portfolio documentation

- Professional README.
- Architecture diagrams.
- Entity relationship diagram.
- Data dictionary.
- Financial methodology.
- Evaluation results.
- Screenshots.
- Portfolio case study.
- Demonstration instructions.
- Interview preparation materials.

Do not skip foundational work to create attractive but nonfunctional screens.

---

# 42. MVP PRIORITIES

The first functional release must prioritize:

1. Structured data ingestion.
2. Data validation.
3. Delivered-but-not-invoiced detection.
4. Contract underbilling detection.
5. Unauthorized discount detection.
6. Payment reconciliation exceptions.
7. Revenue Evidence Dossier.
8. Investigation case management.
9. Recovery verification.
10. Executive financial overview.
11. Automated testing.
12. Professional documentation.

Additional features must not compromise these core workflows.

A smaller, thoroughly implemented product is preferable to a larger unfinished system.

---

# 43. VISUAL QUALITY ASSURANCE

You must capture actual browser screenshots of implemented pages.

Store them in an organized review directory.

For example:

```text
docs/design/screenshots/
├── landing-desktop.png
├── landing-mobile.png
├── login.png
├── overview.png
├── findings.png
├── investigation-dossier.png
├── document-comparison.png
├── recovery.png
├── data-import.png
├── detection-rules.png
├── reports.png
└── audit-history.png
```

Use actual browser screenshots.

Do not generate mockups and present them as implemented pages.

Review:

- Typography.
- Photography.
- Color consistency.
- Spacing.
- Information hierarchy.
- Table readability.
- Financial formatting.
- Navigation.
- Responsive behavior.
- Accessibility.
- Interaction states.
- Visual originality.

The senior product architect will review these screenshots and may request substantial corrections.

Do not assume that a functional page is automatically visually acceptable.

---

# 44. REQUIRED PROJECT DOCUMENTATION

Maintain the following documentation throughout development:

```text
README.md
docs/PROJECT_STATE.md
docs/IMPLEMENTATION_PLAN.md
docs/DECISIONS.md
docs/PRODUCT_SPECIFICATION.md
docs/architecture/SYSTEM_ARCHITECTURE.md
docs/architecture/DATABASE_SCHEMA.md
docs/architecture/API_CONTRACTS.md
docs/architecture/DATA_DICTIONARY.md
docs/financial-methodology/DETECTION_RULES.md
docs/financial-methodology/FINANCIAL_CLASSIFICATIONS.md
docs/financial-methodology/RECOVERY_METHODOLOGY.md
docs/design/VISUAL_RESEARCH.md
docs/design/DESIGN_SYSTEM.md
docs/design/ASSET_REGISTER.md
docs/testing/TEST_RESULTS.md
docs/testing/DETECTION_EVALUATION.md
docs/SECURITY.md
docs/DEPLOYMENT.md
```

The project state document must identify:

- Current phase.
- Completed work.
- Pending requirements.
- Architectural decisions.
- Repository structure.
- Database schema version.
- Financial methodology.
- Design decisions.
- Known defects.
- Test results.
- Deployment status.
- Outstanding blockers.
- Next implementation objective.

Update it after each accepted development phase.

Another development agent must be able to continue the project using this documentation.

---

# 45. PROHIBITED IMPLEMENTATION SHORTCUTS

Do not implement:

- Fake buttons.
- Hardcoded financial metrics.
- Placeholder charts presented as real.
- Fabricated financial evidence.
- Fake testimonials.
- Invented commercial results.
- Invented accuracy percentages.
- Nonfunctional filters.
- Decorative settings.
- Broken navigation.
- Disconnected application screens.
- Unverified deployment claims.
- Unnecessary AI integrations.
- Incomplete core workflows.

Do not silently substitute mock data for database integration.

Temporary development fixtures are permitted only when clearly identified, isolated and removed or replaced before acceptance.

---

# 46. PROHIBITED VISUAL SHORTCUTS

Do not implement:

- Generic AI-generated dashboards.
- Unmodified shadcn/ui templates.
- Repetitive KPI card grids.
- Predictable bento layouts.
- Purple-blue gradients.
- Excessive rounded rectangles.
- Glassmorphism.
- Glowing cards.
- Floating geometric illustrations.
- Generic startup icons.
- AI-generated photography.
- Artificial reference screenshots.
- Identical page compositions.
- Decorative charts.
- Generic startup landing-page templates.

Do not simply recolor a standard dashboard and describe it as original.

Every visual decision must be intentional.

---

# 47. PHASE COMPLETION REPORTING

At the end of each phase, report:

1. Phase completed.
2. Implementation summary.
3. Files created.
4. Files modified.
5. Architectural decisions.
6. Dependencies added.
7. Commands executed.
8. Tests executed.
9. Actual test results.
10. Screenshots where applicable.
11. Known issues.
12. Incomplete requirements.
13. Security considerations.
14. Assumptions.
15. Required next actions.
16. External access requirements.

Do not report unsupported statements such as:

- Everything works perfectly.
- All tests passed.
- The application is production-ready.

Provide concrete, reproducible evidence.

Clearly distinguish completed work from planned work.

---

# 48. INITIAL EXECUTION INSTRUCTIONS

Start working now.

Your immediate assignment is to execute the initial repository inspection, product specification and technical foundation phases.

Do not respond with only a proposed implementation plan.

Actually create or modify the necessary repository files.

Your first implementation checkpoint must include:

- Repository inspection.
- Documented implementation plan.
- Product specification.
- Financial classification definitions.
- Technical architecture.
- Initial relational database schema.
- Database migrations.
- Frontend project initialization.
- Backend project initialization.
- Docker development configuration.
- Environment configuration template.
- Basic backend health endpoint.
- Initial automated tests.
- Project state documentation.
- Visual research documentation.
- Initial design tokens and asset acquisition plan.

Inspect the actual environment before selecting commands.

Run available tests and verify that the foundation starts successfully.

Do not fabricate execution results.

Do not deploy externally or require paid services during this initial checkpoint.

Do not implement the complete frontend using temporary generic styling.

Before full visual implementation, verify the selected references, obtain appropriate licensed production photography and establish the documented design system.

After completing the initial checkpoint, provide the required implementation report for senior architect review.

Do not proceed beyond the review checkpoint until instructed.

---

# 49. FINAL QUALITY STANDARD

Invisible Revenue must become a real, coherent financial investigation product.

The completed application must be:

- Functional.
- Financially consistent.
- Explainable.
- Evidence-driven.
- Reproducible.
- Maintainable.
- Appropriately secure.
- Thoroughly tested.
- Visually distinctive.
- Professionally documented.
- Suitable for technical interviews.
- Suitable for business and financial demonstrations.

The objective is not merely to finish another portfolio project.

The objective is to demonstrate the ability to understand a genuine business problem and transform it into a credible, technically sophisticated and thoughtfully designed software product.

Begin implementation now.