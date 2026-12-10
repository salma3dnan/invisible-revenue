# PRODUCT SPEC

Approved requirements (not implementation claims).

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

