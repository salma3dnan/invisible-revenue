"""Rule D for cash application and receivables controls."""

from collections import defaultdict

from app.detection.model import Finding, ZERO, amount, grouped

RECONCILIATION = "payment_reconciliation_exception"


def detect_payments(snapshot, billing, policy):
    payments = {row.ref: row for row in snapshot.rows("payments", "received", "posted", "cleared", "installment_received")}
    allocations = grouped(snapshot.rows("payment_allocations", "allocated", "posted", "applied"), "payment_ref")
    refunds = grouped(snapshot.rows("refunds", "approved", "paid", "posted", "settled"), "payment_ref")
    arrangements = grouped(snapshot.rows("payment_arrangements", "approved", "active"), "invoice_ref")
    posted = defaultdict(lambda: ZERO)
    application_evidence = defaultdict(list)
    signatures = defaultdict(list)
    findings = []

    def emit(code, subject, category, expected, actual, explanation, inputs, evidence):
        difference = abs(actual - expected)
        if difference >= policy.minimum_variance:
            findings.append(Finding(
                code, subject, category, expected, actual, difference, explanation, inputs,
                tuple(evidence), (policy.as_of - subject["recorded_on"]).days,
            ))

    for payment_ref in sorted(set(allocations) - payments.keys()):
        for allocation in allocations[payment_ref]:
            emit("D.INVALID_ALLOCATION", allocation, RECONCILIATION, ZERO, allocation["amount"],
                 "The allocation has no eligible received payment as of the reporting date.",
                 {"reason": "missing_or_ineligible_receipt"}, [])

    for receipt in payments.values():
        rows = sorted(allocations[receipt.ref], key=lambda row: (row["recorded_on"], row.ref))
        refund_rows = [row for row in refunds[receipt.ref] if row["recorded_on"] >= receipt["recorded_on"]]
        refund_total = amount(refund_rows)
        net_receipt = max(receipt["amount"] - refund_total, ZERO)
        allocated = amount(rows)
        cash_inputs = {"gross_receipt": receipt["amount"], "recognized_refunds": refund_total,
                       "net_receipt": net_receipt, "recorded_allocations": allocated}
        if net_receipt > allocated:
            emit("D.UNALLOCATED", receipt, "unallocated_cash", net_receipt, allocated,
                 "Received cash net of recognized refunds exceeds recorded applications.",
                 cash_inputs, [*rows, *refund_rows])
        if allocated + refund_total > receipt["amount"]:
            emit("D.RECEIPT_OVERALLOCATED", receipt, RECONCILIATION, receipt["amount"], allocated + refund_total,
                 "Recorded allocations and refunds exceed the original receipt.", cash_inputs, [*rows, *refund_rows])

        signature = defaultdict(lambda: ZERO)
        funds = net_receipt
        for allocation in rows:
            invoice = billing.invoices.get(allocation["invoice_ref"])
            reason = None
            if invoice is None:
                reason = "invoice_not_issued_as_of"
            elif billing_customer := snapshot.contract_customers.get(invoice["contract_ref"]):
                if billing_customer != receipt["customer_ref"]:
                    reason = "different_customer"
            else:
                reason = "invoice_customer_unverified"
            if (reason is None
                    and allocation["recorded_on"] < max(receipt["recorded_on"], invoice["recorded_on"])):
                reason = "allocation_predates_receipt_or_invoice"
            if reason:
                emit("D.INVALID_ALLOCATION", allocation, RECONCILIATION, ZERO, allocation["amount"],
                     "This application cannot settle the invoice because its customer, document or date is invalid.",
                     {"reason": reason, "invoice_reference": allocation["invoice_ref"]},
                     [row for row in (receipt, invoice) if row is not None])
                funds = max(funds - allocation["amount"], ZERO)
                continue

            weighted_amount = min(allocation["amount"], funds)
            funds -= weighted_amount
            posted[invoice.ref] += weighted_amount
            signature[invoice.ref] += allocation["amount"]
            application_evidence[invoice.ref].extend([receipt, allocation, *refund_rows])

        if signature and receipt["amount"] > ZERO:
            key = (receipt["customer_ref"], receipt["recorded_on"], receipt["amount"], tuple(sorted(signature.items())))
            signatures[key].append(receipt)

    for receipts in signatures.values():
        first, *duplicates = sorted(receipts, key=lambda row: row.ref)
        for receipt in duplicates:
            emit("D.POSSIBLE_DUPLICATE", receipt, "possible_duplicate_payment", ZERO, receipt["amount"],
                 "Another receipt has the same customer, date, amount and invoice application signature.",
                 {"matching_receipt": first.ref, "confirmation_required": True},
                 [first, *allocations[first.ref], *allocations[receipt.ref]])

    outstanding = ZERO
    covered_by_arrangements = ZERO
    for invoice in billing.invoices.values():
        key = invoice.ref
        credit_rows = billing.credits.get(key, [])
        lines = billing.invoice_lines.get(key, [])
        line_total = amount(lines)
        age = (policy.as_of - invoice["recorded_on"]).days
        emit("D.INVOICE_LINE_VARIANCE", invoice, RECONCILIATION, invoice["amount"], line_total,
             "The invoice header differs from the sum of its valid lines.",
             {"invoice_header": invoice["amount"], "valid_invoice_lines": line_total}, lines)

        credits = amount(credit_rows)
        due = max(invoice["amount"] - credits, ZERO)
        applied = posted[key]
        balance = max(due - applied, ZERO)
        arrangements_in_force = [
            row for row in arrangements[key]
            if invoice["recorded_on"] <= row["approved_on"] <= policy.as_of
        ]
        covered = min(balance, amount(arrangements_in_force))
        outstanding += balance
        covered_by_arrangements += covered
        uncovered_due = due - covered
        settlement = {"invoice_header": invoice["amount"], "approved_credits": credits,
                      "authorized_arrangement_balance": covered, "funded_applications": applied,
                      "uncovered_outstanding_balance": balance - covered}
        evidence = [*credit_rows, *arrangements_in_force, *application_evidence[key]]
        if applied > due:
            emit("D.INVOICE_OVERPAID", invoice, "invoice_overpayment", due, applied,
                 "Funded invoice applications exceed the invoice amount net of recognized credit notes.",
                 settlement, evidence)
        elif age > policy.payment_grace_days and applied < uncovered_due:
            emit("D.INVOICE_PARTIAL" if applied > ZERO else "D.INVOICE_UNPAID", invoice, "outstanding_receivable",
                 uncovered_due, applied,
                 "Applications leave an outstanding invoice balance beyond the payment grace period and approved arrangements.",
                 settlement, evidence)

    return findings, {"outstanding_receivables": outstanding,
                      "arranged_receivables": covered_by_arrangements}
