# IMPLEMENTATION PLAN

Approved requirements (not implementation claims).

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




## Technical foundation review gate (2026-12-10)
Authorized work is limited to the existing initial technical foundation, not data engineering, detection, investigation case management or the fully designed landing page.

| Acceptance criterion | Status | Evidence / outstanding work |
|---|---|---|
| Original Git commits and eight root documents | Verified at session start | Remote `main=0c869f7`; ancestor `204196e` preserved |
| Python API and readiness endpoint | Local pass | 8 pytest tests, including DB readiness and credential redaction |
| Original Alembic revision and initial schema | SQLite pass | Upgrade/downgrade verified; PostgreSQL required for full acceptance |
| PostgreSQL Compose services | Configured only | Docker executable/server unavailable locally |
| GitHub Actions backend and web CI | Configured only | Requires actual GitHub Actions workflow result |
| Next.js frontend / TypeScript | Configured only | npm package registry DNS error prevents local install/build |
| Financial Intelligence Archive research | Documented | Photography not acquired/approved; browser visual tests not executed |
| Auth, complete schema, detection, recovery | Explicitly deferred | Must not be represented as implemented |

Stop for architect review after verifiable publication; do not mark Phase 2 complete without PostgreSQL, Docker and web build checks.
