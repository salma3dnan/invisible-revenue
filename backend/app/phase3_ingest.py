"""Internal parsing and validation; no public upload endpoint."""
import csv
import hashlib
import io
from decimal import Decimal, InvalidOperation
from datetime import date

MAX_BYTES=10*1024*1024
MAX_ROWS=50000

def parse_source(data: bytes, extension: str):
    if len(data)>MAX_BYTES:
        raise ValueError("File exceeds size limit")
    if extension==".csv":
        reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
        if not reader.fieldnames or len(set(reader.fieldnames))!=len(reader.fieldnames):
            raise ValueError("Invalid or duplicate headers")
        rows=reader
    elif extension==".xlsx":
        from openpyxl import load_workbook
        import zipfile
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if sum(x.file_size for x in archive.infolist())>50*1024*1024:
                raise ValueError("Workbook exceeds expanded size limit")
        book=load_workbook(io.BytesIO(data),read_only=True,data_only=False,keep_links=False)
        try:
            iterator=book.active.iter_rows(values_only=True)
            headers=next(iterator)
            if any(not isinstance(h,str) for h in headers) or len(set(headers))!=len(headers):
                raise ValueError("Invalid or duplicate headers")
            rows=[]
            for i, row in enumerate(iterator):
                if i>=MAX_ROWS:
                    raise ValueError("Too many rows")
                rows.append(dict(zip(headers,row)))
        finally:
            book.close()
    else:
        raise ValueError("Unsupported file type")
    result=[]
    digest=hashlib.sha256(data).hexdigest()
    for i,row in enumerate(rows,2):
        if i>MAX_ROWS+1:
            raise ValueError("Too many rows")
        if None in row or any(v is None for v in row.values()):
            raise ValueError(f"Malformed row {i}")
        if any(isinstance(v,str) and v.startswith(("=","+","@","-")) for v in row.values()):
            raise ValueError(f"Unsafe cell at row {i}")
        if "amount" in row:
            try:
                amount=Decimal(str(row["amount"]))
                if not amount.is_finite() or amount<0 or amount>=Decimal("1e16") or amount!=amount.quantize(Decimal(".01")):
                    raise ValueError()
            except (InvalidOperation,ValueError):
                raise ValueError(f"Invalid amount at row {i}") from None
            row["amount"]=amount
            if row.get("currency")!="MYR":
                raise ValueError(f"Unsupported currency at row {i}")
        if "recorded_on" in row:
            row["recorded_on"]=date.fromisoformat(str(row["recorded_on"])[:10])
        row["source_row"]=i
        row["source_digest"]=digest
        result.append(row)
    return result
