from datetime import date
from decimal import Decimal

from app.detection.billing import Billing, detect_billing
from app.detection.model import Policy, Snapshot, Source, split_cents

ISSUED_ON = date(2025, 1, 1)
AS_OF = date(2025, 2, 1)


def row(table, reference, status, value=None, **fields):
    defaults = {
        "reference": reference, "status": status, "recorded_on": ISSUED_ON,
        "source_file": f"{table}.csv", "source_row": 2, "source_digest": "0" * 64,
    }
    if value is not None:
        defaults["amount"] = Decimal(value)
    return Source(table, {**defaults, **fields})


def snapshot(*rows):
    return Snapshot({table: [item for item in rows if item.table == table]
                     for table in {row.table for row in rows}}, {"K": "C"})


def billing_results(*rows, policy=Policy(AS_OF)):
    sources = snapshot(*rows)
    return detect_billing(sources, Billing.from_snapshot(sources), policy)


def test_grace_boundary_and_cancellation():
    schedule = row("billing_schedules", "S", "milestone_due", "120.00", contract_ref="K")
    delivery = row("service_deliveries", "D", "completed", "120.00", schedule_ref="S")
    term = row("billing_terms", "T", "agreed", schedule_ref="S", due_on=ISSUED_ON, grace_until=AS_OF)
    assert billing_results(schedule, delivery, term) == []
    [finding] = billing_results(schedule, delivery, term, policy=Policy(date(2025, 2, 2)))
    assert (finding.code, finding.discrepancy) == ("A.UNBILLED", Decimal("120.00"))
    assert [source["reference"] for source in finding.payload()["source_references"]] == ["S", "T", "D"]
    cancellation = row("service_cancellations", "X", "approved", delivery_ref="D", approved_on=ISSUED_ON)
    assert billing_results(schedule, delivery, cancellation) == []


def test_amendment_partial_billing_credit_and_discount_overlap():
    schedule = row("billing_schedules", "S", "milestone_due", "120.00", contract_ref="K")
    amended = row("contract_amendments", "S", "approved", "110.00", contract_ref="K")
    invoice = row("invoices", "I", "issued", "80.00", contract_ref="K")
    lines = [
        row("invoice_lines", str(i), "issued", "40.00", invoice_ref="I", schedule_ref="S")
        for i in range(2)
    ]
    credit = row("credit_notes", "N", "approved", "5.00", invoice_ref="I")
    discount = row("invoice_discounts", "D", "applied", "20.00", invoice_ref="I")
    results = {result.code: result for result in billing_results(schedule, amended, invoice, *lines, credit, discount)}
    assert results["B.UNDERBILLED"].expected == Decimal("85.00")
    assert results["B.UNDERBILLED"].actual == Decimal("75.00")
    assert results["C.UNAUTHORIZED_DISCOUNT"].discrepancy == Decimal("20.00")
    assert sum(result.exposure for result in results.values()) == Decimal("30.00")
    approval = row("discount_approvals", "P", "approved", "20.00", contract_ref="K")
    assert [item.code for item in billing_results(schedule, amended, invoice, *lines, credit, discount, approval)] == [
        "B.UNDERBILLED"
    ]


def test_policy_rounds_down_and_attribution_preserves_cents():
    invoice = row("invoices", "I", "issued", "9.99", contract_ref="K")
    discount = row("invoice_discounts", "D", "applied", "0.02", invoice_ref="I")
    [finding] = billing_results(invoice, discount, policy=Policy(AS_OF, discount_limit_bps=19))
    assert finding.expected == Decimal("0.01")
    assert finding.discrepancy == Decimal("0.01")
    assert split_cents(Decimal("0.01"), {"b": Decimal("0.01"), "a": Decimal("0.01")}) == {
        "a": Decimal("0.01"), "b": Decimal("0.00"),
    }


def payment_results(*rows):
    from app.detection.payments import detect_payments

    sources = snapshot(*rows)
    return detect_payments(sources, Billing.from_snapshot(sources), Policy(AS_OF, payment_grace_days=0))


def payment_sources(net="100.00"):
    return [
        row("billing_schedules", "S", "milestone_due", net, contract_ref="K"),
        row("invoices", "I", "issued", net, contract_ref="K"),
        row("invoice_lines", "L", "issued", net, invoice_ref="I", schedule_ref="S"),
    ]


def test_duplicate_and_overpayment_do_not_count_as_exposure():
    rows = payment_sources()
    for ref in ("P1", "P2"):
        rows.extend([
            row("payments", ref, "received", "60.00", customer_ref="C"),
            row("payment_allocations", f"A-{ref}", "allocated", "60.00", payment_ref=ref, invoice_ref="I"),
        ])
    findings, _ = payment_results(*rows)
    assert {finding.code: finding.discrepancy for finding in findings} == {
        "D.POSSIBLE_DUPLICATE": Decimal("60.00"), "D.INVOICE_OVERPAID": Decimal("20.00"),
    }
    assert sum(finding.exposure for finding in findings) == Decimal("0.00")


def test_partial_payment_and_unallocated_cash_are_distinct():
    rows = [
        *payment_sources(),
        row("payments", "P", "received", "75.00", customer_ref="C"),
        row("payment_allocations", "A", "allocated", "50.00", payment_ref="P", invoice_ref="I"),
    ]
    findings, controls = payment_results(*rows)
    assert {finding.code: finding.discrepancy for finding in findings} == {
        "D.UNALLOCATED": Decimal("25.00"), "D.INVOICE_PARTIAL": Decimal("50.00"),
    }
    assert controls["outstanding_receivables"] == Decimal("50.00")
    arrangement = row("payment_arrangements", "T", "approved", "50.00", invoice_ref="I", approved_on=ISSUED_ON)
    findings, controls = payment_results(*rows, arrangement)
    assert [finding.code for finding in findings] == ["D.UNALLOCATED"]
    assert controls["arranged_receivables"] == Decimal("50.00")


def test_wrong_customer_and_overallocated_receipt_are_control_variances():
    findings, _ = payment_results(
        *payment_sources(),
        row("payments", "P", "received", "60.00", customer_ref="OTHER"),
        row("payment_allocations", "A", "allocated", "70.00", payment_ref="P", invoice_ref="I"),
    )
    assert {finding.code: finding.discrepancy for finding in findings} == {
        "D.RECEIPT_OVERALLOCATED": Decimal("10.00"), "D.INVALID_ALLOCATION": Decimal("70.00"),
        "D.INVOICE_UNPAID": Decimal("100.00"),
    }
    assert not any(finding.exposure for finding in findings)


def test_valid_credits_and_refunds_reduce_balances():
    findings, controls = payment_results(
        *payment_sources(),
        row("credit_notes", "N", "approved", "10.00", invoice_ref="I"),
        row("payments", "P", "received", "100.00", customer_ref="C"),
        row("refunds", "R", "settled", "10.00", payment_ref="P"),
        row("payment_allocations", "A", "allocated", "90.00", payment_ref="P", invoice_ref="I"),
    )
    assert findings == []
    assert controls["outstanding_receivables"] == Decimal("0.00")


def test_invoice_issued_after_line_creation_still_covers_obligation():
    schedule = row("billing_schedules", "S", "milestone_due", "120.00", contract_ref="K")
    delivery = row("service_deliveries", "D", "completed", "120.00", schedule_ref="S")
    invoice = row("invoices", "I", "issued", "120.00", contract_ref="K", recorded_on=date(2025, 1, 3))
    line = row("invoice_lines", "L", "issued", "120.00", invoice_ref="I", schedule_ref="S")
    assert billing_results(schedule, delivery, invoice, line) == []


def test_single_discount_approval_cannot_be_reused():
    first = row("invoices", "I1", "issued", "90.00", contract_ref="K")
    second = row("invoices", "I2", "issued", "90.00", contract_ref="K")
    applied = [
        row("invoice_discounts", f"D{index}", "applied", "10.00", invoice_ref=invoice.ref)
        for index, invoice in enumerate((first, second))
    ]
    approval = row("discount_approvals", "D", "approved", "10.00", contract_ref="K")
    [finding] = billing_results(second, first, *applied, approval)
    assert finding.subject.ref == "I2"
    assert finding.discrepancy == Decimal("10.00")


def test_exact_amendment_takes_precedence_over_ambiguous_date_matches():
    schedule = row("billing_schedules", "S", "milestone_due", "120.00", contract_ref="K")
    exact = row("contract_amendments", "S", "approved", "80.00", contract_ref="K")
    other = row("contract_amendments", "ZZ", "approved", "120.00", contract_ref="K")
    invoice = row("invoices", "I", "issued", "80.00", contract_ref="K")
    line = row("invoice_lines", "L", "issued", "80.00", invoice_ref="I", schedule_ref="S")
    assert billing_results(schedule, exact, other, invoice, line) == []


def test_approved_but_unpaid_refund_leaves_unallocated_cash():
    findings, _ = payment_results(
        *payment_sources(),
        row("payments", "P", "received", "110.00", customer_ref="C"),
        row("refunds", "R", "approved", "10.00", payment_ref="P"),
        row("payment_allocations", "A", "allocated", "100.00", payment_ref="P", invoice_ref="I"),
    )
    assert [(finding.code, finding.discrepancy) for finding in findings] == [
        ("D.UNALLOCATED", Decimal("10.00"))
    ]
