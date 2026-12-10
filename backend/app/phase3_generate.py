"""Generate reproducible fictional Malaysian financial source files."""

import argparse
import csv
import json
import random
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path


def generate(root: Path, seed=2026, *, customers=400, contracts=750):
    if not 1 <= customers <= contracts:
        raise ValueError("Choose at least one customer and one contract per customer")
    rng = random.Random(seed)
    root.mkdir(parents=True, exist_ok=True)
    rows = {name: [] for name in (
        "customers", "contracts", "contract_amendments", "billing_schedules", "billing_terms",
        "service_deliveries", "service_cancellations", "discount_approvals", "invoices",
        "invoice_lines", "invoice_discounts", "credit_notes", "payment_arrangements",
        "payments", "payment_allocations",
    )}
    truth = []

    def add(table, **row):
        rows[table].append(row)

    def record(reference, scenario, expected, actual):
        truth.append({
            "reference": reference, "scenario": scenario,
            "expected": f"{expected:.2f}", "actual": f"{actual:.2f}",
        })

    for index in range(customers):
        add("customers", reference=f"C{index:04}", name=f"Fictional MY Services Customer {index:04} Sdn Bhd")

    for index in range(contracts):
        contract = f"K{index:04}"
        customer = f"C{index % customers:04}"
        amount = Decimal(rng.randrange(100000, 1000000)) / 100
        add("contracts", reference=contract, customer_ref=customer, amount=f"{amount * 12:.2f}", currency="MYR")
        for month in range(1, 13):
            key = f"{contract}-{month:02}"
            recorded_on = date(2025, month, 15)
            common = {"recorded_on": recorded_on, "currency": "MYR"}
            scenario = index % 50 == 0
            expected = amount
            schedule_status = "milestone_due"
            delivery_status = "completed"
            if scenario and month == 2:
                expected -= 100
                add("contract_amendments", reference=key, contract_ref=contract, amount=expected,
                    status="approved", **common)
                record(key, "approved_amendment", expected, expected)
            if scenario and month == 1:
                schedule_status = "cancelled"
                delivery_status = "cancelled"
                record(key, "approved_cancellation", 0, 0)
            if scenario and month == 12:
                record(key, "billing_grace_period", expected, 0)
            add("billing_schedules", reference=key, contract_ref=contract,
                amount=expected, status=schedule_status, **common)
            due_on = date(2025, 12, 28) if scenario and month == 12 else recorded_on
            add("billing_terms", reference=key, schedule_ref=key, recorded_on=recorded_on,
                due_on=due_on, grace_until=due_on + timedelta(days=7), status="agreed")
            add("service_deliveries", reference=key, schedule_ref=key,
                amount=expected, status=delivery_status, **common)
            if scenario and month == 1:
                add("service_cancellations", reference=key, delivery_ref=key,
                    recorded_on=recorded_on, approved_on=recorded_on - timedelta(days=2), status="approved")
            if scenario and month in (1, 3, 12):
                if month == 3:
                    record(key, "missing_invoice", expected, 0)
                continue

            billed = expected
            invoice_status = "issued"
            if scenario and month == 4:
                billed -= 100
                record(key, "underbilling", expected, billed)
            if scenario and month in (5, 6):
                billed -= 100
                if month == 5:
                    record(key, "unauthorized_discount", expected, billed)
                else:
                    add("discount_approvals", reference=key, contract_ref=contract,
                        amount=100, status="approved", **common)
                    record(key, "approved_discount", billed, billed)
            if scenario and month == 7:
                record(key, "milestone_split_invoicing", expected, billed)

            line_amounts = [billed]
            if scenario and month == 7:
                line_amounts = [Decimal("100.00"), billed - 100]
            for part, invoice_amount in enumerate(line_amounts, 1):
                invoice = key if part == 1 else f"{key}-{part}"
                add("invoices", reference=invoice, contract_ref=contract,
                    amount=invoice_amount, status=invoice_status, **common)
                add("invoice_lines", reference=invoice, invoice_ref=invoice, schedule_ref=key,
                    amount=invoice_amount, status=invoice_status, **common)

                if scenario and month in (5, 6):
                    add("invoice_discounts", reference=invoice, invoice_ref=invoice,
                        amount=100, status="applied", **common)
                allocated = invoice_amount
                paid = invoice_amount
                payment_status = "received"
                if scenario and month == 8:
                    paid += 75
                    record(key, "unallocated_payment_balance", paid, allocated)
                if scenario and month == 9:
                    add("credit_notes", reference=invoice, invoice_ref=invoice,
                        amount=100, status="approved", **common)
                    paid -= 100
                    allocated = paid
                    record(key, "approved_credit_note", paid, allocated)
                if scenario and month == 10:
                    add("payment_arrangements", reference=invoice, invoice_ref=invoice,
                        amount=100, approved_on=recorded_on, installment_due_on=recorded_on + timedelta(days=30),
                        status="approved", **common)
                    paid -= 100
                    allocated = paid
                    record(key, "valid_payment_arrangement", paid, allocated)
                add("payments", reference=invoice, customer_ref=customer,
                    amount=paid, status=payment_status, **common)
                add("payment_allocations", reference=invoice, payment_ref=invoice, invoice_ref=invoice,
                    amount=allocated, status="allocated", **common)

    for table, records in rows.items():
        with (root / f"{table}.csv").open("w", newline="", encoding="utf-8") as destination:
            writer = csv.DictWriter(destination, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    (root / "ground_truth.json").write_text(json.dumps(truth, indent=2) + "\n", encoding="utf-8")
    return {table: len(records) for table, records in rows.items()}, len(truth)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--customers", type=int, default=400)
    parser.add_argument("--contracts", type=int, default=750)
    options = parser.parse_args()
    print(generate(options.root, options.seed, customers=options.customers, contracts=options.contracts))
