"""Rules A through C for overdue billing obligations and applied discounts."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import timedelta

from app.detection.model import Finding, ZERO, amount, grouped, policy_allowance, split_cents

ISSUED = ("issued", "paid", "partially_paid", "overdue", "open", "sent", "posted")
BILLABLE = ("milestone_due", "due", "billable", "active", "completed")
EXPOSURE = "suspected_revenue_exposure"


@dataclass
class Billing:
    invoices: dict
    invoice_lines: dict
    schedule_lines: dict
    schedules: dict
    credits: dict

    @classmethod
    def from_snapshot(cls, snapshot):
        invoices = {row.ref: row for row in snapshot.rows("invoices", *ISSUED)}
        schedules = {row.ref: row for row in snapshot.rows("billing_schedules")}
        lines = [
            row for row in snapshot.rows("invoice_lines", *ISSUED)
            if row["invoice_ref"] in invoices
            and row["recorded_on"] >= invoices[row["invoice_ref"]]["recorded_on"]
            and row["schedule_ref"] in schedules
            and schedules[row["schedule_ref"]]["contract_ref"] == invoices[row["invoice_ref"]]["contract_ref"]
        ]
        credits = [
            row for row in snapshot.rows("credit_notes", "approved", "issued", "posted")
            if row["invoice_ref"] in invoices
            and row["recorded_on"] >= invoices[row["invoice_ref"]]["recorded_on"]
        ]
        return cls(invoices, grouped(lines, "invoice_ref"), grouped(lines, "schedule_ref"), schedules,
                   grouped(credits, "invoice_ref"))


def _discounts(snapshot, billing, policy):
    """Share the contract/date approval pool once and attribute discounts to schedules."""
    discounts = [
        row for row in snapshot.rows("invoice_discounts", "applied", "posted")
        if row["invoice_ref"] in billing.invoices
        and row["recorded_on"] >= billing.invoices[row["invoice_ref"]]["recorded_on"]
    ]
    approvals = defaultdict(list)
    for row in snapshot.rows("discount_approvals", "approved"):
        approvals[(row["contract_ref"], row["recorded_on"])].append(row)
    remaining = {key: amount(rows) for key, rows in approvals.items()}
    reductions = defaultdict(lambda: ZERO)
    schedule_evidence = defaultdict(list)
    findings = []

    for invoice_ref, rows in sorted(grouped(discounts, "invoice_ref").items()):
        invoice = billing.invoices[invoice_ref]
        total = amount(rows)
        allowance = policy_allowance(invoice["amount"] + total, policy.discount_limit_bps)
        key = (invoice["contract_ref"], invoice["recorded_on"])
        authorization = min(max(total - allowance, ZERO), remaining.get(key, ZERO))
        remaining[key] = remaining.get(key, ZERO) - authorization
        permitted = min(total, allowance + authorization)
        lines = billing.invoice_lines.get(invoice_ref, [])
        weights = {ref: amount(items) for ref, items in grouped(lines, "schedule_ref").items()}
        for schedule_ref, portion in split_cents(total, weights).items():
            reductions[schedule_ref] += portion
            schedule_evidence[schedule_ref].extend([*rows, *approvals[key]])
        if total - permitted >= policy.minimum_variance:
            findings.append(Finding(
                "C.UNAUTHORIZED_DISCOUNT", invoice, EXPOSURE, permitted, total, total - permitted,
                "Applied discounts exceed the policy allowance and unused approved exception amount.",
                {"invoice_net": invoice["amount"], "applied_discounts": total,
                 "policy_basis_points": policy.discount_limit_bps, "policy_allowance": allowance,
                 "approval_consumed": authorization, "schedule_attribution": split_cents(total, weights)},
                (*rows, *approvals[key], *lines), (policy.as_of - invoice["recorded_on"]).days,
            ))
    return findings, reductions, schedule_evidence


def detect_billing(snapshot, billing, policy):
    findings, discount_reductions, discount_evidence = _discounts(snapshot, billing, policy)
    deliveries = grouped(snapshot.rows("service_deliveries"), "schedule_ref")
    cancellations = grouped(
        [row for row in snapshot.rows("service_cancellations", "approved")
         if row["approved_on"] <= policy.as_of], "delivery_ref"
    )
    terms = grouped(snapshot.rows("billing_terms", "agreed", "approved", "active"), "schedule_ref")
    amendments = grouped(snapshot.rows("contract_amendments", "approved"), "contract_ref")
    milestone_counts = Counter((row["contract_ref"], row["recorded_on"]) for row in billing.schedules.values())

    for schedule in billing.schedules.values():
        if schedule["status"] not in BILLABLE:
            continue
        ref = schedule.ref
        term = max(terms[ref], key=lambda row: (row["recorded_on"], row.ref), default=None)
        try:
            grace_end = term["grace_until"] if term else schedule["recorded_on"] + timedelta(
                days=policy.fallback_billing_grace_days)
        except OverflowError:
            continue
        if policy.as_of <= grace_end:
            continue
        schedule_deliveries = deliveries[ref]
        exception_rows = [row for delivery in schedule_deliveries for row in cancellations[delivery.ref]]
        eligible = [row for row in schedule_deliveries if row["status"] not in
                    ("cancelled", "canceled", "non_billable", "nonbillable") and not cancellations[row.ref]]
        completed = [row for row in eligible if row["status"] in ("completed", "delivered")]
        lines = billing.schedule_lines.get(ref, [])
        if schedule_deliveries and not eligible:
            continue

        candidates = [
            row for row in amendments[schedule["contract_ref"]]
            if row.ref == ref or (row["recorded_on"] == schedule["recorded_on"]
                                  and milestone_counts[(schedule["contract_ref"], schedule["recorded_on"])] == 1)
        ]
        amendment = max(candidates, key=lambda row: (row["recorded_on"], row.ref), default=None)
        obligation = amendment["amount"] if amendment else schedule["amount"]
        excluded = amount(row for row in schedule_deliveries if row not in eligible)
        due = max(obligation - excluded, ZERO)
        age = (policy.as_of - grace_end).days
        evidence = [*schedule_deliveries, *exception_rows, *lines]
        evidence.extend(row for row in (term, amendment) if row is not None)
        inputs = {"schedule_amount": schedule["amount"], "amended_obligation": obligation,
                  "excluded_delivery_amount": excluded, "grace_until": grace_end.isoformat()}

        if not lines:
            expected = min(due, amount(completed))
            if expected >= policy.minimum_variance:
                findings.append(Finding(
                    "A.UNBILLED", schedule, EXPOSURE, expected, ZERO, expected,
                    "Completed billable delivery value remains uninvoiced after the grace period.",
                    {**inputs, "completed_delivery_amount": amount(completed), "valid_invoice_amount": ZERO},
                    tuple(evidence), age,
                ))
            continue

        invoices = [billing.invoices[key] for key in sorted({line["invoice_ref"] for line in lines})]
        credits = []
        approved_credit = ZERO
        for invoice in invoices:
            invoice_credits = billing.credits.get(invoice.ref, [])
            credits.extend(invoice_credits)
            weights = {key: amount(rows) for key, rows in grouped(
                billing.invoice_lines[invoice.ref], "schedule_ref").items()}
            approved_credit += split_cents(min(amount(invoice_credits), invoice["amount"]), weights)[ref]
        billed = amount(lines)
        discount = min(discount_reductions[ref], due)
        credit = min(approved_credit, billed)
        expected = max(due - discount - credit, ZERO)
        actual = billed - credit
        gap = expected - actual
        if gap >= policy.minimum_variance:
            findings.append(Finding(
                "B.UNDERBILLED", schedule, EXPOSURE, expected, actual, gap,
                "Contractual billing exceeds valid invoicing after adjusting for credits and assigning applied discounts to rule C.",
                {**inputs, "valid_invoice_lines": billed, "applied_discounts_excluded": discount,
                 "allocated_approved_credit": credit},
                (*evidence, *invoices, *credits, *discount_evidence[ref]), age,
            ))
    return findings
