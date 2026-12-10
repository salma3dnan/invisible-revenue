"""Reproducible synthetic source files; labels are separate from inputs."""
import csv
import json
import random
from pathlib import Path
from datetime import date
from decimal import Decimal

def generate(root: Path, seed=2026):
    rng = random.Random(seed)
    root.mkdir(parents=True, exist_ok=True)
    rows = {k: [] for k in ("customers","contracts","billing_schedules","service_deliveries","invoices","invoice_lines","payments","payment_allocations")}
    truth = []
    def add(table, **row):
        rows[table].append(row)
    for i in range(400):
        add("customers", reference=f"C{i:04}", name=f"Synthetic Customer {i:04}")
    for i in range(750):
        c = f"K{i:04}"
        customer = f"C{i%400:04}"
        amount = Decimal(rng.randrange(1000,10000))
        add("contracts", reference=c, customer_ref=customer, amount=str(amount*12), currency="MYR")
        for month in range(1,13):
            key=f"{c}-{month:02}"
            day=date(2025,month,15).isoformat()
            common=dict(recorded_on=day,status="completed",currency="MYR")
            add("billing_schedules",reference=key,contract_ref=c,amount=str(amount),**common)
            add("service_deliveries",reference=key,schedule_ref=key,amount=str(amount),**common)
            if i%50==0 and month==3:
                truth.append(dict(reference=key,scenario="missing_invoice",expected=str(amount),actual="0.00"))
                continue
            billed=amount
            if i%50==1 and month==4:
                billed=amount-Decimal("100.00")
                truth.append(dict(reference=key,scenario="underbilling",expected=str(amount),actual=str(billed)))
            add("invoices",reference=key,contract_ref=c,amount=str(billed),**common)
            add("invoice_lines",reference=key,invoice_ref=key,schedule_ref=key,amount=str(billed),**common)
            add("payments",reference=key,customer_ref=customer,amount=str(billed),**common)
            add("payment_allocations",reference=key,payment_ref=key,invoice_ref=key,amount=str(billed),**common)
    for table, records in rows.items():
        with (root/f"{table}.csv").open("w",newline="",encoding="utf-8") as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    (root/"ground_truth.json").write_text(json.dumps(truth,indent=2)+"\n")
    return {k:len(v) for k,v in rows.items()}, len(truth)

if __name__ == "__main__":
    import sys
    print(generate(Path(sys.argv[1])))
