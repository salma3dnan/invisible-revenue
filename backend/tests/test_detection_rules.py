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
