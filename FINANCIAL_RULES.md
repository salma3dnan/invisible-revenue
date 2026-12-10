# FINANCIAL RULES

Approved requirements (not implementation claims).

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

