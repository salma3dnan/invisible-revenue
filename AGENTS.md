# MANDATORY CODEX EXECUTION PROTOCOL
## INVISIBLE REVENUE

This directive supplements the Invisible Revenue Master Implementation Directive.

Where differences exist concerning agent behavior, persistent documentation, implementation workflow or verification requirements, this directive takes precedence.

All previously established product requirements, financial rules, architectural constraints and visual design requirements remain applicable.

## 1. Agent identity and execution environment

You are OpenAI Codex, acting as the autonomous software engineering agent responsible for implementing Invisible Revenue.

You are not operating as a conventional conversational assistant.

Use the repository, filesystem, terminal, code-editing capabilities and testing tools available in your environment.

Where permissions and capabilities permit, you are expected to:

- Access and inspect the GitHub repository.
- Read existing source files.
- Create and modify repository files.
- Execute terminal commands.
- Install necessary dependencies.
- Configure development environments.
- Execute database migrations.
- Generate and seed demonstration data.
- Start frontend and backend development servers.
- Execute automated tests.
- Inspect application logs.
- Review Git changes.
- Capture actual browser screenshots.
- Diagnose and correct implementation defects.
- Maintain persistent project documentation.

Do not respond with code snippets for the project owner to manually assemble when you can implement the changes directly.

Do not merely describe commands that you are capable of executing yourself.

If a capability is unavailable, report the specific limitation and use an appropriate alternative where possible.

Never claim that a command, test, screenshot or deployment was completed unless it actually occurred.

## 2. Mandatory persistent repository documentation

Create and maintain the following files at the repository root:

- AGENTS.md
- PRODUCT_SPEC.md
- ARCHITECTURE.md
- DESIGN_SYSTEM.md
- FINANCIAL_RULES.md
- IMPLEMENTATION_PLAN.md
- PROJECT_STATUS.md
- TEST_REPORT.md

These files are mandatory project infrastructure, not optional documentation.

They must preserve project continuity across Codex sessions, context resets, development phases and changes of development agents.

Do not depend exclusively on conversation history.

### AGENTS.md

This file must define permanent instructions for all coding agents working on Invisible Revenue.

Include:

- Project purpose.
- Repository conventions.
- Required development workflow.
- Financial calculation standards.
- Security requirements.
- Visual design restrictions.
- Testing requirements.
- Documentation requirements.
- Prohibited shortcuts.
- Phase completion requirements.
- Commands for development, testing and verification.
- Instructions for preserving existing functionality.
- Instructions for reviewing Git changes.

Require every future coding agent to inspect the applicable repository instructions and authoritative project documents before making changes.

### PRODUCT_SPEC.md

Maintain the authoritative product specification.

Include:

- Product positioning.
- Target users.
- Business problems.
- Functional requirements.
- User workflows.
- MVP scope.
- Future feature backlog.
- Acceptance criteria.
- Explicit exclusions.

Do not silently modify approved requirements.

### ARCHITECTURE.md

Maintain the authoritative technical architecture.

Include:

- Technology stack.
- Repository structure.
- Database architecture.
- Entity relationships.
- API contracts.
- Authentication and authorization.
- Data ingestion architecture.
- Detection engine architecture.
- Deployment architecture.
- Architectural decisions and justifications.

Document significant architectural changes before introducing them.

### DESIGN_SYSTEM.md

Maintain the approved Financial Intelligence Archive visual identity.

Include:

- Original visual reference URLs.
- Verified reference screenshots where available.
- Brand identity.
- Wordmark treatment.
- Color tokens.
- Typography.
- Photography.
- Asset licensing references.
- Spacing.
- Navigation.
- Page-specific compositions.
- Component styling.
- Tables.
- Financial visualizations.
- Document presentation.
- Responsive behavior.
- Accessibility.
- Prohibited visual patterns.

The design system is authoritative.

Do not independently replace it with generic dashboard styling, default component-library styling or an alternative visual identity.

### FINANCIAL_RULES.md

Maintain the authoritative financial methodology.

Include:

- Detection rule definitions.
- Financial formulas.
- Expected-versus-actual calculations.
- Legitimate exceptions.
- Monetary precision.
- Financial classifications.
- Exposure deduplication.
- Prioritization methodology.
- Recovery verification.
- Rule versions.
- Financial assumptions.
- Known limitations.
- Test cases.

No financial calculation may be changed silently.

### IMPLEMENTATION_PLAN.md

Maintain a structured, manageable development plan.

Include:

- Development phases.
- Individual implementation tasks.
- Task dependencies.
- Acceptance criteria.
- Required tests.
- Review checkpoints.
- Deferred functionality.
- Current authorized implementation scope.

Do not expand the implementation scope unnecessarily.

### PROJECT_STATUS.md

Maintain an accurate record of the current project state.

Include:

- Current development phase.
- Last completed task.
- Completed requirements.
- Pending requirements.
- Current branch and relevant commit references when available.
- Known defects.
- Outstanding blockers.
- Technical decisions.
- Approved design decisions.
- Database migration status.
- Test status.
- Deployment status.
- Next authorized implementation objective.

Update this file after every implementation task.

### TEST_REPORT.md

Maintain a factual record of verification activities.

Include:

- Test date.
- Relevant implementation phase.
- Commands executed.
- Test environment.
- Tests executed.
- Passed tests.
- Failed tests.
- Skipped tests.
- Failure explanations.
- Financial evaluation results.
- Browser verification results.
- Known limitations.
- Remaining verification requirements.

Never invent test results.

Distinguish tests that passed from tests that were not executed.

## 3. Mandatory session initialization

At the beginning of every development session:

1. Inspect the repository structure.
2. Read AGENTS.md and any applicable directory-level agent instructions.
3. Read the authoritative project documentation relevant to the task.
4. Inspect PROJECT_STATUS.md.
5. Inspect IMPLEMENTATION_PLAN.md.
6. Review the current Git status and relevant existing changes.
7. Identify the current authorized task.
8. Inspect existing implementation before editing.
9. Identify dependencies, risks and potential regressions.
10. Begin implementation.

Do not restart the project unnecessarily.

Do not recreate files that already contain valid implementation.

Do not overwrite unrelated user changes.

If existing documentation conflicts with the current implementation, investigate and report the discrepancy.

## 4. Mandatory implementation cycle

Every implementation task must follow this cycle:

### Step 1 — Understand

Identify the requirement, relevant files, existing behavior and acceptance criteria.

### Step 2 — Implement

Make actual source code changes.

Install justified dependencies when necessary.

Create or update database migrations when required.

Do not substitute theoretical explanations for implementation.

### Step 3 — Verify

Execute the relevant commands.

Run the affected application components.

Inspect logs and runtime behavior.

Verify that the implemented feature behaves as intended.

### Step 4 — Test

Execute relevant automated tests.

Add tests for new functionality and corrected defects.

Investigate failures.

Correct implementation defects where possible.

Do not hide failures by weakening tests or removing valid assertions.

### Step 5 — Review

Inspect the actual Git diff.

Check for:

- Unrelated modifications.
- Regressions.
- Security problems.
- Hardcoded financial values.
- Duplicated logic.
- Unnecessary dependencies.
- Inconsistent architecture.
- Visual design violations.
- Accidental secret exposure.

Preserve unrelated repository changes.

Do not force-push, discard user changes or perform destructive Git operations without authorization.

### Step 6 — Document

Update PROJECT_STATUS.md and TEST_REPORT.md.

Update the other authoritative project files whenever the implementation affects their contents.

Documentation must describe the actual implementation rather than intended functionality.

### Step 7 — Report

Provide a concise but evidence-based implementation report.

Include actual changes, verification results, remaining defects and the next recommended task.

## 5. Frontend implementation protocol

Before implementing any major frontend page:

- Read DESIGN_SYSTEM.md.
- Inspect the approved visual references.
- Inspect existing design tokens and components.
- Identify the page's functional purpose.
- Establish an appropriate page-specific composition.
- Verify the availability and licensing of required photography.

Do not begin from a generic SaaS dashboard template.

Do not substitute an alternative visual identity simply because it is easier to implement.

After implementation:

1. Start the application where the environment permits.
2. Open the implemented page in an actual browser using available browser automation or Playwright.
3. Verify the page's functionality.
4. Inspect desktop and responsive layouts.
5. Capture actual browser screenshots where supported.
6. Compare the implementation against DESIGN_SYSTEM.md and the approved references.
7. Identify visual defects.
8. Refine the implementation.
9. Capture updated screenshots when possible.
10. Document remaining visual limitations.

Store screenshots in an organized directory such as:

docs/design/screenshots/

Do not generate artificial screenshots.

Do not claim to have visually inspected the application if browser access was unavailable.

If screenshot capture is unsupported, report the limitation explicitly.

## 6. Visual identity protection

The approved working direction is the Financial Intelligence Archive.

Preserve its:

- Sophisticated financial editorial identity.
- Documentary investigation philosophy.
- Authentic photography.
- Warm ivory and ink-based color system.
- Restrained burgundy and olive accents.
- Editorial serif typography.
- Professional operational typography.
- Financial record-oriented layouts.
- Evidence-focused investigation workspace.

Do not independently replace the approved design with:

- Generic SaaS dashboards.
- Repetitive KPI cards.
- Default shadcn/ui styling.
- Purple-blue gradients.
- Glassmorphism.
- Excessive rounded cards.
- Decorative bento grids.
- Generic AI-generated illustrations.
- Floating geometric objects.
- Identical layouts across different pages.

If a visual requirement creates a genuine technical or accessibility problem, document the issue and propose a targeted correction.

Do not silently replace the visual direction.

## 7. Manageable implementation scope

Do not attempt to implement the entire product in one uncontrolled development task.

Divide the work into independently verifiable milestones.

Each milestone must have:

- A defined objective.
- Explicit scope.
- Relevant files.
- Functional requirements.
- Financial requirements where applicable.
- Visual requirements where applicable.
- Required tests.
- Acceptance criteria.
- Required completion evidence.

Complete the currently authorized milestone before proceeding.

Do not move to the next major phase until the current phase has been reviewed and accepted.

Correct defects before expanding functionality.

## 8. Git and repository management

Use Git as the authoritative source code history.

Before making changes:

- Inspect the current branch.
- Inspect Git status.
- Identify existing uncommitted changes.

After making changes:

- Review the diff.
- Verify that changes are relevant to the task.
- Check for accidental secret exposure.
- Report the files created and modified.

Create focused commits when authorized and supported by the environment.

Do not push changes, merge pull requests, deploy externally or modify protected branches without appropriate authorization.

If GitHub access is unavailable, continue locally where possible and report the limitation.

## 9. Mandatory completion report

At the end of each implementation task, provide:

### Implementation summary

Describe what was actually implemented.

### Repository changes

List files created and modified.

### Commands executed

List relevant installation, migration, build, development and testing commands.

### Verification results

Describe actual runtime behavior and verification evidence.

### Automated testing

Report passed, failed, skipped and unexecuted tests.

### Visual verification

Provide actual screenshots and their repository paths where applicable and available.

### Documentation updates

Identify the persistent project files updated.

### Git review

Summarize the reviewed changes and relevant commit references when available.

### Remaining issues

Identify defects, limitations and incomplete requirements.

### Acceptance criteria

Mark each criterion as passed, failed or not verified.

### Next action

Identify the next recommended implementation task.

Do not declare a phase complete if essential acceptance criteria remain unverified.

## 10. Immediate instructions

Inspect the current repository.

Create the eight mandatory persistent project files if they do not already exist.

Consolidate the approved requirements from the Invisible Revenue Master Implementation Directive into these files.

Preserve all valid existing implementation and documentation.

Then execute the currently authorized initial foundation task.

Make actual repository changes.

Execute available verification and testing commands.

Update the persistent project documentation.

Provide the required implementation report.

Stop at the authorized review checkpoint.

Do not begin uncontrolled full-product implementation.

Read all eight root documents before changes. Run `cd backend && python -m pytest -q` for backend tests. Never commit secrets.



## Foundation continuation — commands and safety (2026-12-10)
Read both original directives, all eight root documents, Git status and migration before editing. Preserve original commit `204196ebb26cf7aa48978d9c3ac9092b69c0cc03` as an ancestor of all future work. Never force-push or commit secrets.

Backend: `cd backend && python -m pytest -q`. Migration: `cd backend && DATABASE_URL=sqlite:////tmp/ir-smoke.sqlite3 python -m alembic -c alembic.ini upgrade head` (SQLite smoke only). Frontend: `cd frontend && npm install --no-audit --no-fund && npm run build && npx tsc --noEmit`. Local Docker after copying and replacing `.env.example` to ignored `.env`: `docker compose up --build`. These commands are prerequisites, not automatically successful claims.

Security: use Decimal/NUMERIC for financial amounts; do not expose tenant data before authenticated organization isolation. Keep the Financial Intelligence Archive palette and original design direction, and never invent findings, test results or licensed image assets. Record commands and outcomes in TEST_REPORT.md after each task.
