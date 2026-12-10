"""CSV and archival PDF renderers for saved report data."""
import csv
import io
import re
from decimal import Decimal
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

TITLES = {
    "executive": "Executive financial report",
    "findings": "Investigation findings report",
    "dossier": "Revenue Evidence Dossier",
    "recovery": "Verified recovery and audit summary",
}
MONEY = {"suspected_exposure", "confirmed_exposure", "verified_recovery", "remaining_recoverable",
         "outstanding_receivables", "unallocated_cash", "verified_gross", "recovery_adjustments"}
METHOD = (
    "Outstanding receivables and unallocated cash come from the selected detection snapshot. "
    "Suspected exposure includes eligible open or in-review findings. Confirmed exposure uses "
    "human decisions recorded by the cutoff. Verified recovery uses recorded settlement evidence."
)


def label(value):
    return value.replace("_", " ").capitalize()


def provenance(row):
    return " | ".join(
        f"{ref['source_file']} row {ref['source_row']} / {ref['table']} {ref['reference']} / SHA-256 {ref['source_sha256']}"
        for ref in row["evidence"].get("source_references", [])
    )


def findings_rows(payload, *, detailed=False):
    for row in payload["findings"]:
        key = row["finding_id"]
        reference = row["subject_reference"]
        source = provenance(row)
        if detailed:
            yield (key, row["rule_code"], row["classification"], row["priority"], row["status"],
                   reference, row["report_exposure"], row["reporting_date"], source)
        else:
            yield (reference, row["rule_code"], row["classification"],
                   row["status"], row["report_exposure"])


def recovery_rows(payload):
    for row in payload["settlements"]:
        yield (row["finding_id"], row["allocation_ref"], row["settled_on"], row["verified_at"],
               row.get("net_amount", row["amount"]))


def safe_cell(value):
    value = "" if value is None else str(value)
    # Spreadsheet engines may strip whitespace/control bytes before evaluating a cell.
    candidate = value.lstrip()
    candidate = re.sub(r"^[\s\x00-\x20\x7f\ufeff]+", "", candidate)
    if value.startswith(("\t", "\r", "\n")) or candidate.startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def render_csv(payload, kind):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\r\n")
    def write(row):
        writer.writerow([safe_cell(cell) for cell in row])
    run = payload["run"] or {}
    context = (payload["id"], payload["organization"], payload["basis"], payload["created_at"],
               payload["cutoff"], run.get("reporting_date"), run.get("run_id"), run.get("rule_version"),
               run.get("source_sha256"))
    context_headers = ("report_id", "organization", "basis", "generated_at", "cutoff", "reporting_date",
                       "run_id", "rule_version", "source_sha256")
    if kind == "findings" or kind == "dossier":
        columns = ("finding_id", "rule", "classification", "priority", "status", "source_reference",
                   "suspected_exposure_myr", "finding_reporting_date", "provenance")
        rows = findings_rows(payload, detailed=True)
    elif kind == "recovery":
        columns = ("finding_id", "allocation_reference", "settled_on", "verified_at", "net_verified_myr")
        rows = recovery_rows(payload)
    else:
        columns = ("metric", "value", "unit")
        rows = ((key, value, "MYR" if key in MONEY else "count") for key, value in payload["totals"].items())
    write((*context_headers, *columns))
    for row in rows:
        write((*context, *row))
    return output.getvalue().encode("utf-8")


def render_pdf(payload, kind):
    output = io.BytesIO()
    title = TITLES[kind]
    document = SimpleDocTemplate(output, pagesize=A4, leftMargin=42, rightMargin=42,
                                 topMargin=50, bottomMargin=52, title=title,
                                 author="Invisible Revenue", invariant=1)
    ink = colors.HexColor("#26231f")
    burgundy = colors.HexColor("#652d3c")
    stone = colors.HexColor("#e3dacf")
    title_style = ParagraphStyle("Title", fontName="Times-Roman", fontSize=29, leading=32,
                                 textColor=ink, spaceAfter=14)
    heading = ParagraphStyle("Heading", fontName="Times-Bold", fontSize=15, leading=19,
                             textColor=burgundy, spaceBefore=12, spaceAfter=6, keepWithNext=True)
    body = ParagraphStyle("Body", fontName="Helvetica", fontSize=9, leading=13, textColor=ink)
    number = ParagraphStyle("Number", parent=body, alignment=TA_RIGHT)
    story = []

    def paragraph(value, style=body):
        if value is None:
            value = "Unavailable"
        return Paragraph(escape(str(value)), style)

    def text(value, style=body):
        story.append(paragraph(value, style))

    def table(headers, rows, widths, money_column=None):
        cells = [[paragraph(value) for value in headers]]
        for row in rows:
            cells.append([paragraph(value, number if i == money_column else body) for i, value in enumerate(row)])
        if len(cells) == 1:
            text("No records in this section.")
            return
        section = LongTable(cells, colWidths=widths, repeatRows=1, hAlign="LEFT", splitInRow=1)
        section.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), stone), ("LINEBELOW", (0, 0), (-1, 0), 0.65, burgundy),
            ("LINEBELOW", (0, 1), (-1, -1), 0.2, stone), ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(section)

    def money(amount):
        return "Unavailable" if amount is None else f"MYR {Decimal(amount):,.2f}"

    run = payload["run"] or {}
    text(title, title_style)
    text(payload["organization"])
    text(f"Report {payload['id']} · {label(payload['basis'])}")
    text(f"Generated {payload['created_at']} · Evidence cutoff {payload['cutoff']}")
    if run:
        text(f"Reporting date {run['reporting_date']} · Rule set {run['rule_version']}")
        text(f"Run {run['run_id']}")
        text(f"Source SHA-256 {run['source_sha256']}")
    else:
        text("No detection run is available for this snapshot.")
    story.append(Spacer(1, 10))
    text(METHOD)
    text("Financial position", heading)
    rows = ((label(key), money(value) if key in MONEY else value) for key, value in payload["totals"].items())
    table(("Measure", "Amount or count"), rows, (350, 160), 1)

    if kind in {"findings", "dossier"}:
        text("Findings", heading)
        table(("Reference", "Rule", "Classification", "Status", "Suspected exposure"),
              ((*row[:-1], money(row[-1])) for row in findings_rows(payload)), (92, 66, 126, 82, 144), 4)
        for row in payload["findings"]:
            text(f"{row['subject_reference']} · {row['rule_code']}", heading)
            text(f"Observation variance {money(row['discrepancy'])} · Age at cutoff {row['age_days']} days")
            if kind == "dossier":
                evidence = row["evidence"]
                text(f"Expected {money(row.get('expected_amount'))} · Actual {money(row.get('actual_amount'))}")
                text(evidence.get("explanation", ""))
                for step in evidence.get("calculation_steps", []):
                    text(step)
            text(provenance(row) or "No source reference recorded.")
    if kind in {"recovery", "dossier"}:
        text("Verified settlements", heading)
        table(("Finding", "Allocation", "Settled on", "Verified at", "Verified amount"),
              ((*row[:-1], money(row[-1])) for row in recovery_rows(payload)), (112, 85, 70, 109, 134), 4)
        text("Recorded audit events", heading)
        table(("Occurred at", "Actor", "Event", "Record"),
              ((row["occurred_at"], row["email"], label(row["action"]), row["finding_id"])
               for row in payload["audit"]), (116, 118, 156, 120))
    if payload.get("recovery_exceptions"):
        text("Unresolved settlement exceptions", heading)
        table(("Allocation", "Review required"), ((row["allocation_ref"], label(row.get("reason") or row.get("warning") or "unresolved"))
              for row in payload["recovery_exceptions"]), (210, 300))
    if kind == "executive":
        text("Department exposure", heading)
        table(("Department", "Suspected exposure"), ((key, money(value)) for key, value in
              sorted(payload["department_exposure"].items())), (350, 160), 1)
        text("Open investigation aging", heading)
        table(("Age at cutoff", "Investigations"), sorted(payload.get("investigation_aging", {}).items()), (350, 160), 1)
        if payload["comparison"]:
            other = payload["comparison"]
            text("Detection-run comparison", heading)
            text(f"{other['reporting_date']} · Rule set {other['rule_version']} · SHA-256 {other['source_sha256']}")
            table(("Snapshot measure", "Selected run", "Comparison run"),
                  ((label(key), run.get("summary", {}).get(key), other["summary"].get(key)) for key in
                   ("finding_count", "suspected_revenue_exposure", "outstanding_receivables")), (270, 120, 120))
        for category, entries in payload["groups"].items():
            text(f"By {category}", heading)
            table(("Category", "Findings"), sorted(entries.items()), (350, 160), 1)
        text("Data freshness", heading)
        text(payload["import_quality"]["latest_accepted_at"])
        table(("Import outcome", "Events"), sorted(payload["import_quality"]["outcomes"].items()),
              (350, 160), 1)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(ink)
        canvas.setFont("Helvetica", 8)
        canvas.drawString(42, A4[1] - 31, "INVISIBLE REVENUE  /  FINANCIAL INTELLIGENCE ARCHIVE")
        canvas.drawRightString(A4[0] - 42, 29, f"{title}  /  {doc.page}")
        canvas.restoreState()

    document.build(story, onFirstPage=footer, onLaterPages=footer)
    return output.getvalue()
