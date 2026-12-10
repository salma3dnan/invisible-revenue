"""Text cells from financial source files must stay inert in spreadsheets."""
import pytest

from app.workspace.report_exports import safe_cell


@pytest.mark.parametrize("value", ["=1+1", "  +7", "\tplain", "\rplain", "\ufeff@sum", "\x00-1", "\u2003=1"])
def test_spreadsheet_formula_prefix(value):
    assert safe_cell(value) == "'" + value


def test_normal_text_and_decimal():
    assert safe_cell("INV-002") == "INV-002"
    assert safe_cell("150.00") == "150.00"
