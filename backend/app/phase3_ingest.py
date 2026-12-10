"""Bounded CSV and Excel parsing for the offline financial importer."""

import csv
import hashlib
import io
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from zipfile import BadZipFile, ZipFile

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 50_000
MAX_REPORTED_ERRORS = 100
RESERVED_COLUMNS = {"source_row", "source_digest"}
DATE_COLUMNS = {"recorded_on", "due_on", "grace_until", "approved_on", "installment_due_on"}


class SourceValidationError(ValueError):
    def __init__(self, message, source_row=1, *, code="invalid_source"):
        self.source_row = source_row
        self.code = code
        self.row_errors = (self,)
        super().__init__(f"{message} at row {source_row}")


class SourceRowErrors(SourceValidationError):
    def __init__(self, errors):
        super().__init__("Source contains invalid records", errors[0].source_row)
        self.row_errors = tuple(errors)


def _read_rows(data, extension):
    if extension == ".csv":
        yield from csv.reader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        return
    if extension != ".xlsx":
        raise SourceValidationError("Unsupported file type")

    from openpyxl import load_workbook
    from openpyxl.utils.exceptions import InvalidFileException
    from xml.etree.ElementTree import ParseError

    try:
        with ZipFile(io.BytesIO(data)) as archive:
            if sum(member.file_size for member in archive.infolist()) > 50 * 1024 * 1024:
                raise SourceValidationError("Workbook exceeds expanded size limit")
        workbook = load_workbook(io.BytesIO(data), read_only=True, keep_links=False)
        try:
            sheet = workbook.active
            if sheet is None:
                raise SourceValidationError("Workbook has no active sheet")
            sheet.reset_dimensions()
            yield from sheet.iter_rows(values_only=True)
        finally:
            workbook.close()
    except (BadZipFile, InvalidFileException, ParseError, KeyError, OSError) as error:
        raise SourceValidationError("Invalid workbook") from error


def _validate_row(row, source_row):
    if any(value is None or value == "" for value in row.values()):
        raise SourceValidationError("Empty cell", source_row, code="empty_cell")
    if any(isinstance(value, str) and value.lstrip().startswith(("=", "+", "@", "-"))
           for value in row.values()):
        raise SourceValidationError("Unsafe cell", source_row, code="unsafe_cell")
    if "amount" in row:
        try:
            amount = Decimal(str(row["amount"]))
            if (not amount.is_finite() or amount < 0 or amount >= Decimal("1e16")
                    or amount != amount.quantize(Decimal(".01"))):
                raise ValueError
        except (InvalidOperation, ValueError):
            raise SourceValidationError("Invalid amount", source_row, code="invalid_amount") from None
        row["amount"] = amount
        if row.get("currency") != "MYR":
            raise SourceValidationError("Unsupported currency", source_row, code="invalid_currency")
    for column in DATE_COLUMNS.intersection(row):
        value = row[column]
        try:
            row[column] = value.date() if isinstance(value, datetime) else date.fromisoformat(str(value))
        except ValueError:
            raise SourceValidationError(f"Invalid date in {column}", source_row, code="invalid_date") from None


def parse_source(data: bytes, extension: str, *, column_mapping=None):
    if len(data) > MAX_BYTES:
        raise SourceValidationError("File exceeds size limit")
    mapping = column_mapping or {}
    digest = hashlib.sha256(data).hexdigest()
    result = []
    errors = []
    source_row = 1
    reader = _read_rows(data, extension)
    try:
        raw_headers = next(reader, ())
        if (not raw_headers or any(not isinstance(header, str) or not header.strip()
                                   for header in raw_headers)
                or mapping.keys() - set(raw_headers)):
            raise SourceValidationError("Invalid headers or column mapping")
        headers = [mapping.get(header, header) for header in raw_headers]
        if (any(not isinstance(header, str) or not header.strip() for header in headers)
                or len(set(raw_headers)) != len(raw_headers)
                or len(set(headers)) != len(headers) or RESERVED_COLUMNS.intersection(headers)):
            raise SourceValidationError("Invalid or duplicate mapped headers")

        while True:
            source_row += 1
            values = next(reader, None)
            if values is None:
                if errors:
                    raise SourceRowErrors(errors)
                return result
            if source_row > MAX_ROWS + 1:
                raise SourceValidationError("Too many rows", source_row)
            try:
                if len(values) != len(headers):
                    raise SourceValidationError("Malformed row", source_row, code="malformed_row")
                row = dict(zip(headers, values))
                _validate_row(row, source_row)
            except SourceValidationError as error:
                errors.append(error)
                if len(errors) == MAX_REPORTED_ERRORS:
                    raise SourceRowErrors(errors) from None
            else:
                result.append({**row, "source_row": source_row, "source_digest": digest})
    except (csv.Error, UnicodeError) as error:
        raise SourceValidationError("Malformed CSV", source_row) from error
    finally:
        reader.close()
