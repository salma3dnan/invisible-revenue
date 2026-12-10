from app.phase3_ingest import parse_source
from app.phase3_generate import generate
from decimal import Decimal
import pytest

def test_deterministic(tmp_path):
    a,b=tmp_path/"a",tmp_path/"b"
    counts,truth=generate(a)
    assert generate(b)==(counts,truth)
    assert counts["customers"]==400 and counts["contracts"]==750
    assert counts["service_deliveries"]==9000 and truth==30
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
