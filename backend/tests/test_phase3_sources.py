from app.phase3_ingest import parse_source
from app.phase3_generate import generate
from decimal import Decimal
import pytest

def test_deterministic(tmp_path):
    a,b=tmp_path/"a",tmp_path/"b"
    counts,truth=generate(a)
    assert generate(b)==(counts,truth)
    assert counts["customers"]==400 and counts["contracts"]==750
    assert counts["service_deliveries"]==9000 and truth==165
    for f in a.iterdir():
        assert f.read_bytes()==(b/f.name).read_bytes()

def test_precision():
    row=parse_source(b"reference,amount,currency\nA,12.34,MYR\n",".csv")[0]
    assert row["amount"]==Decimal("12.34") and row["source_row"]==2
    for value in ("12.345","NaN","Infinity"):
        with pytest.raises(ValueError):
            parse_source(f"amount,currency\n{value},MYR\n".encode(),".csv")

def test_formula_rejected():
    with pytest.raises(ValueError):
        parse_source(b"reference\n=1+1\n",".csv")


def test_excel_column_mapping():
    from io import BytesIO

    from openpyxl import Workbook

    book = Workbook()
    book.active.append(["Source reference", "Customer name"])
    book.active.append(["C1", "Fictional company"])
    contents = BytesIO()
    book.save(contents)
    mapping = {"Source reference": "reference", "Customer name": "name"}
    [row] = parse_source(contents.getvalue(), ".xlsx", column_mapping=mapping)
    assert row["reference"] == "C1"
    assert row["name"] == "Fictional company"
    assert row["source_row"] == 2


def test_parser_reports_invalid_source_row():
    with pytest.raises(ValueError) as error:
        parse_source(b"reference,recorded_on\nA,2026-01-01\nB,2026-01-01-extra\n", ".csv")
    assert error.value.source_row == 3


def test_small_dataset_has_all_anomaly_scenarios(tmp_path):
    import json

    counts, _ = generate(tmp_path, customers=2, contracts=3)
    assert counts["service_deliveries"] == 36
    truth = json.loads((tmp_path / "ground_truth.json").read_text())
    assert {row["scenario"] for row in truth} >= {
        "missing_invoice", "underbilling", "unauthorized_discount", "unallocated_payment_balance",
    }
    for path in tmp_path.glob("*.csv"):
        assert "scenario" not in path.read_text().splitlines()[0]
