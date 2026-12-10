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


## Phase 4 implementation methodology

The offline engine evaluates dated source records visible through the
selected reporting date. It stores version `1.0.2` with the effective
parameters and the source snapshot digest. MYR inputs and outputs use
Decimal and NUMERIC. The default variance threshold is MYR 0.01.

| Rule | Calculation and evidence treatment |
| --- | --- |
| A | A billable milestone with completed delivery and no valid invoice lines is eligible the day after its grace end. Value is bounded by both eligible completed delivery and the adjusted milestone amount. An explicit agreed grace date takes precedence over the configurable fallback grace applied to the schedule date. Cancelled and non-billable deliveries are excluded. |
| B | The latest effective schedule amount is the obligation unless an approved exact-reference amendment or an unambiguous same-contract, same-date amendment supplies a replacement. Actual billing sums valid lines across invoices. Approved credits are allocated to schedules and reduce both the valid invoiced amount and expected settlement amount. The rule sets aside applied discount amounts for C. |
| C | Reconstruct invoice gross as header net plus documented applied discounts. Floor the percentage allowance to cents. Apply remaining same-contract, same-invoice-date approval amounts once, in invoice-reference order. The uncovered applied discount is potential exposure. Documented discounts across schedules are split proportionally with largest-remainder cent allocation and stable tie breaking. |
| D | Compare receipts, recognized refunds and recorded applications. Only paid, posted or settled refunds reduce the receipt balance. Apply valid funds in posting-date/reference order, with customer and date checks, and cap application at remaining receipt funds. Compare funded settlement against the invoice less authorized credit. Flag header/line variance, unallocated cash, possible duplicate receipts with matching invoice applications, invalid applications, overapplications, and partial or unpaid invoices after a configurable payment grace period. An approved arrangement keeps its covered amount visible as a receivable and excludes it from Phase 4 partial-payment findings. |

A and B are mutually exclusive for a schedule in a run. B removes the
documented discount component and C evaluates that component against
authorization. Only A, B and C contribute to suspected revenue
exposure. Rule D control variances may describe related events and
remain review amounts. Outstanding receivables, arranged receivables
and unallocated cash remain separate. Phase 4 records zero verified
recovery because verified recovery has its own later workflow.

Each observation records the calculation, inputs, source lineage,
rule version, review action, and priority rationale. Priority considers
amount, age, and classification. Possible duplicate receipts require
bank-side corroboration. This version works with the Phase 3 MYR-specific
input model, which has no bank transaction identifier, tax breakdown,
or dated discount policy history. The offline caller supplies its
organization-wide discount ceiling. The detector interprets approval
records as contract-and-date pools because approval records have no
invoice foreign key or authorization window. The invoice-to-schedule
relationship supports grouped billing and partial invoices. It cannot
identify one particular delivery from an invoice line in a milestone
shared by multiple deliveries. Overdue installment scoring and
recovery workflows are later phases.

## Phase 7 case accounting

The current overview uses one explicitly identified detection run for
suspected exposure, outstanding receivables and unallocated cash.
Suspected exposure totals open and in-review observations only. A human
decision pins a confirmed amount to one observed finding and requires
it to remain within the observed exposure. A positive confirmation
records the supporting billing schedules. Later detection snapshots
cannot confirm the same schedule again. The finding remains visible
in the register and the overview omits the overlapping exposure.
Confirmed totals come from case reviews and remain visible after closure. Verified recovery comes
from unique settlement events and is shown independently. An issued
invoice or confirmed case alone creates no verified recovery.

Recovery requires a validated allocation to a distinct corrective
invoice for the same contract and schedule. The invoice, receipt and
allocation must have consistent dates and customer relationships.
Posted credits and settled refunds constrain the available value.
A recovery uses a whole funded allocation and may not consume an
allocation twice or exceed the case's remaining confirmed amount.
Later refunds and reversals require a separate reconciliation workflow.

## Phase 8 reporting and recovery reconciliation

A report stores the selected run's immutable source date, rule version,
fingerprint and control balances. Historical reports reconstruct
investigation status from audit events through run completion. Current
reports freeze decisions, recovery and investigation status at
generation. A current dossier can pin an earlier evidence observation.
Confirmation and recovery are organization-level operational measures,
or case-level for a dossier. They use the explicit decision cutoff
independently of the selected run's source reporting date.

Positive suspected exposure uses open and in-review observations and
excludes schedules already claimed by a different run. Report rows
carry both the observed and included exposure. Outstanding receivables
and unallocated cash use the selected run's stored controls. Department
exposure uses recorded contract assignments known at the cutoff.
Absent or conflicting attribution is labeled Unattributed. Open-case
age is the number of days from first detection to the decision cutoff.

Current reports reconcile recorded settlements before freezing totals.
An owner can also run reconciliation from Recovery. A source-marked
void or reversal of the verified allocation reduces it by its original
verified amount. Posted refunds linked to a receipt reduce a uniquely
attributable recovery only to the extent the remaining receipt funds
fail to cover it. Shared receipt shortfalls, pending refunds,
ineligible dates or statuses, and later credit evidence can require
manual reconciliation. The workflow displays those exceptions.
Adjustments are append-only, bounded by the original settlement, and
are subtracted from current recovery and historical recovery at their
recording cutoff. An earlier saved report remains immutable. Source
records provide documentary evidence and have no independent bank IDs.

### Recovery verification date boundaries

Corrective invoice validation uses issued lines available through the
review date. Recovery verification excludes allocations recorded after
that date and excludes credits and refunds dated before the linked
invoice or receipt, respectively. A future-dated refund can affect
reconciliation once it becomes eligible. These rules leave the
Phase 4 detector, original fixture and approved control totals intact.
