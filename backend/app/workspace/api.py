"""Interactive financial endpoints. Every entry point authorizes organization scope."""
import base64
import binascii
import logging
import json
from contextlib import contextmanager
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import uuid4

import sqlalchemy as sa
from fastapi import APIRouter, HTTPException, Path, Query, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from starlette.concurrency import run_in_threadpool

from app.db import get_engine
from app.detection.model import Policy, RULES, VERSION
from app.detection.schema import detection_runs
from app.detection.service import execute_detection
from app.identity import now, organizations
from app.identity_schema import memberships
from app.phase3_import import SUPPORTED_SOURCES, _import_file
from app.phase3_ingest import MAX_BYTES, SourceValidationError
from app.phase3_quality import _balance_control
from app.workspace import cases, queries, reporting, report_exports, reconciliation
from app.workspace.access import ZERO, audit, require_member
from app.workspace.reporting_schema import reports
from app.workspace.schema import corrections, events, metadata, recoveries, review

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/workspace/organizations/{org}", tags=["financial workspace"])
OrganizationID = Annotated[int, Path(ge=1, le=2147483647)]
Hash = Annotated[str, Path(pattern=r"^[a-f0-9]{64}$")]
RunQuery = Annotated[str | None, Query(pattern=r"^(all|[a-f0-9]{64})$")]
Offset = Annotated[int, Query(ge=0, le=100000)]
Limit = Annotated[int, Query(ge=1, le=100)]
Reference = Annotated[str, Query(min_length=1, max_length=80)]
Text = Annotated[str, Field(min_length=1, max_length=2000)]
Money = Annotated[Decimal, Field(ge=0, max_digits=26, decimal_places=2)]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Decision(Input):
    status: Literal["in_review", "confirmed", "dismissed", "closed"]
    reason: Text
    run_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    confirmed_amount: Money | None = None


class Assignment(Input):
    assignee_id: int | None = Field(default=None, gt=0, le=2147483647)
    due_on: date | None = None


class Note(Input):
    text: Text


class EvidenceReview(Input):
    run_id: str = Field(pattern=r"^[a-f0-9]{64}$")
    source: str = Field(max_length=80)
    reference: str = Field(max_length=80)
    text: Text


class Correction(Input):
    description: Text
    invoice_ref: str | None = Field(default=None, min_length=1, max_length=80)


class Recovery(Input):
    correction_id: int = Field(gt=0, le=2147483647)
    allocation_ref: str = Field(min_length=1, max_length=80)
    attestation: Text


class DetectionInput(Input):
    as_of: date
    fallback_billing_grace_days: int = Field(default=7, ge=0, le=3650)
    payment_grace_days: int = Field(default=30, ge=0, le=3650)
    discount_limit_bps: int = Field(default=0, ge=0, le=10000)
    minimum_variance: Money = Decimal("0.01")


class ImportInput(Input):
    table: str = Field(max_length=80)
    filename: str = Field(min_length=1, max_length=255)
    content: str = Field(max_length=(MAX_BYTES + 2) // 3 * 4)
    mapping: dict[str, str] = Field(default_factory=dict, max_length=64)
    confirm: Literal[True] | None = None


def wire(value):
    return jsonable_encoder(value, custom_encoder={Decimal: lambda amount: format(amount, ".2f")})


def lock_organization(conn, org):
    if conn.dialect.name == "sqlite":
        conn.exec_driver_sql("BEGIN IMMEDIATE")
    conn.scalar(sa.select(organizations.c.id).where(organizations.c.id == org).with_for_update())


@contextmanager
def scoped(request, org, *, write=False, reporting_request=False):
    with get_engine().begin() as conn:
        if reporting_request and conn.dialect.name == "postgresql":
            conn.exec_driver_sql("SET LOCAL lock_timeout = '5s'")
            conn.exec_driver_sql("SET LOCAL statement_timeout = '20s'")
        if write:
            lock_organization(conn, org)
        actor = require_member(conn, request, org, write=write)
        yield conn, actor


@router.get("/overview")
def read_overview(request: Request, org: OrganizationID):
    with scoped(request, org) as (conn, _):
        return wire(queries.overview(conn, org))


@router.get("/findings")
def read_findings(request: Request, org: OrganizationID, run: RunQuery = None,
                  search: Annotated[str, Query(max_length=100)] = "",
                  module: Literal["A", "B", "C", "D"] | None = None,
                  classification: Annotated[str | None, Query(max_length=50)] = None,
                  priority: Literal["critical", "high", "medium", "low"] | None = None,
                  status: Literal["open", "in_review", "confirmed", "dismissed", "closed"] | None = None,
                  scope: Literal["confirmed"] | None = None,
                  sort: Literal["priority", "amount", "date"] = "priority", offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        latest = queries.latest_run(conn, org)
        if run and run != "all":
            valid = conn.scalar(sa.select(detection_runs.c.run_id).where(
                detection_runs.c.organization_id == org, detection_runs.c.run_id == run))
            if not valid:
                raise HTTPException(404, "Detection run not found.")
        default_run = "all" if scope else latest["run_id"] if latest else None
        active = run or default_run
        source = queries.finding_query(org, None if active == "all" else active, confirmed_only=scope == "confirmed")
        statement = sa.select(source)
        for field, value in ((source.c.classification, classification), (source.c.priority, priority),
                             (source.c.investigation_status, status)):
            if value:
                statement = statement.where(field == value)
        if module:
            statement = statement.where(source.c.rule_code.startswith(module + "."))
        if search:
            statement = statement.where(sa.or_(*(field.icontains(search, autoescape=True)
                for field in (source.c.subject_reference, source.c.rule_code, source.c.finding_id))))
        amount = source.c.confirmed_amount if scope == "confirmed" else source.c.discrepancy
        order = {"priority": source.c.priority_order, "amount": amount.desc(),
                 "date": source.c.detected_at.desc()}[sort]
        return wire({**queries.page(conn, statement.order_by(order, source.c.finding_id), offset, limit),
                     "run_id": active})


@router.get("/findings/{finding_id}")
def read_case(request: Request, org: OrganizationID, finding_id: Hash, run: RunQuery = None):
    with scoped(request, org) as (conn, _):
        return wire(cases.dossier(conn, org, finding_id, run))


@router.get("/findings/{finding_id}/history")
def case_history(request: Request, org: OrganizationID, finding_id: Hash, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        cases.case_row(conn, org, finding_id)
        return wire(queries.page(conn, queries.activity_query(org, finding_id), offset, limit))


@router.post("/findings/{finding_id}/transition")
def change_status(request: Request, org: OrganizationID, finding_id: Hash, data: Decision):
    with scoped(request, org, write=True) as (conn, actor):
        case = cases.case_row(conn, org, finding_id, lock=True)
        cases.transition(conn, org, case, actor["id"], data.status, data.reason, data.run_id,
                         data.confirmed_amount)
        return {"status": data.status}


@router.post("/findings/{finding_id}/assignment")
def assign(request: Request, org: OrganizationID, finding_id: Hash, data: Assignment):
    with scoped(request, org, write=True) as (conn, actor):
        cases.case_row(conn, org, finding_id, lock=True)
        if data.assignee_id and not conn.scalar(sa.select(memberships.c.account_id).where(
            memberships.c.organization_id == org, memberships.c.account_id == data.assignee_id)):
            raise HTTPException(422, "Assignee must belong to this organization.")
        cases.update_review(conn, org, finding_id, data.model_dump())
        audit(conn, org, actor["id"], "assignment_changed", data.model_dump(mode="json"), finding_id)
        return {"saved": True}


@router.post("/findings/{finding_id}/notes")
def add_note(request: Request, org: OrganizationID, finding_id: Hash, data: Note):
    with scoped(request, org, write=True) as (conn, actor):
        cases.case_row(conn, org, finding_id)
        audit(conn, org, actor["id"], "analyst_note", {"text": data.text}, finding_id)
        return {"saved": True}


@router.post("/findings/{finding_id}/evidence-review")
def review_source(request: Request, org: OrganizationID, finding_id: Hash, data: EvidenceReview):
    with scoped(request, org, write=True) as (conn, actor):
        observed = cases.observation(conn, org, finding_id, data.run_id)
        if not any(item["table"] == data.source and item["reference"] == data.reference
                   for item in observed["evidence"]["source_references"]):
            raise HTTPException(422, "Review must reference evidence in this observation.")
        audit(conn, org, actor["id"], "evidence_reviewed", data.model_dump(), finding_id)
        return {"saved": True}


@router.post("/findings/{finding_id}/corrections", status_code=201)
def correct(request: Request, org: OrganizationID, finding_id: Hash, data: Correction):
    with scoped(request, org, write=True) as (conn, actor):
        case = cases.case_row(conn, org, finding_id, lock=True)
        if case["investigation_status"] != "confirmed":
            raise HTTPException(409, "Confirm the investigation before recording a corrective action.")
        if data.invoice_ref:
            verified = conn.execute(sa.select(review).where(review.c.organization_id == org,
                review.c.finding_id == finding_id)).mappings().one_or_none()
            cases.correction_invoice(conn, org, case, verified, data.invoice_ref)
            if conn.scalar(sa.select(corrections.c.id).where(corrections.c.organization_id == org,
                                                             corrections.c.invoice_ref == data.invoice_ref)):
                raise HTTPException(409, "This corrective invoice is already assigned.")
        ident = conn.scalar(sa.insert(corrections).values(organization_id=org, finding_id=finding_id,
            **data.model_dump()).returning(corrections.c.id))
        audit(conn, org, actor["id"], "correction_recorded", {"id": ident, **data.model_dump()}, finding_id)
        return {"id": ident}


@router.post("/findings/{finding_id}/recoveries", status_code=201)
def recover(request: Request, org: OrganizationID, finding_id: Hash, data: Recovery):
    with scoped(request, org, write=True) as (conn, actor):
        case = cases.case_row(conn, org, finding_id, lock=True)
        return wire(cases.verify_recovery(conn, org, case, actor["id"], data.correction_id,
                                          data.allocation_ref, data.attestation))


@router.get("/recoveries")
def recovery_register(request: Request, org: OrganizationID, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        history = sa.select(recoveries, reconciliation.net_amount(org)).where(recoveries.c.organization_id == org).order_by(recoveries.c.id.desc())
        confirmed = conn.scalar(sa.select(sa.func.coalesce(sa.func.sum(review.c.confirmed_amount), ZERO))
                                .where(review.c.organization_id == org))
        verified = conn.scalar(sa.select(sa.func.coalesce(sa.func.sum(reconciliation.net_amount(org)), ZERO))
                               .where(recoveries.c.organization_id == org))
        return wire({**queries.page(conn, history, offset, limit), "confirmed_amount": confirmed,
                     "verified_amount": verified, "remaining_amount": confirmed - verified})


@router.get("/runs")
def runs(request: Request, org: OrganizationID, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        history = sa.select(detection_runs).where(detection_runs.c.organization_id == org).order_by(
            detection_runs.c.detected_at.desc(), detection_runs.c.run_id.desc())
        failed = queries.page(conn, queries.activity_query(org).where(events.c.action == "detection_failed"), 0, 10)
        return wire({**queries.page(conn, history, offset, limit), "recent_failures": failed["items"],
                     "version": VERSION, "rules": {code: text for code, (_, text) in RULES.items()}})


@router.post("/runs")
def execute(request: Request, org: OrganizationID, data: DetectionInput):
    try:
        policy = Policy(**data.model_dump())
    except ValueError as error:
        raise HTTPException(422, str(error)) from None
    with scoped(request, org, write=True) as (conn, actor):
        try:
            with conn.begin_nested():
                result = execute_detection(conn, org, policy)
        except Exception as error:
            logger.error("Detection failed for organization %s (%s)", org, type(error).__name__)
            audit(conn, org, actor["id"], "detection_failed",
                  {"status": "failed", "rule_version": VERSION, **policy.serialized()})
        else:
            audit(conn, org, actor["id"], "detection_reused" if result["reused"] else "detection_completed",
                  {"run_id": result["run_id"], "reporting_date": data.as_of.isoformat()})
            return wire(result)
    raise HTTPException(500, "Detection failed. No results from this attempt were saved.")


@router.get("/records")
def records(request: Request, org: OrganizationID, kind: Literal["customers", "contracts"] = "customers",
            search: Annotated[str, Query(max_length=100)] = "", offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        table, query = queries.scoped_rows(kind, org)
        if search:
            matches = table.c.reference.icontains(search, autoescape=True)
            if "name" in table.c:
                matches |= table.c.name.icontains(search, autoescape=True)
            query = query.where(matches)
        return wire(queries.page(conn, query.order_by(table.c.reference, table.c.id), offset, limit))


@router.get("/records/document")
def document(request: Request, org: OrganizationID, source: Annotated[str, Query(max_length=80)], reference: Reference):
    with scoped(request, org) as (conn, _):
        return wire(cases.record(conn, org, source, reference))


RELATIONSHIPS = ("customers", "contracts", "contract_amendments", "contract_renewals", "billing_schedules",
                 "service_deliveries", "invoices", "invoice_discounts", "discount_approvals", "credit_notes",
                 "payments", "payment_allocations", "findings")


@router.get("/records/related")
def related(request: Request, org: OrganizationID, kind: Literal["customers", "contracts"], reference: Reference,
            relationship: Annotated[str, Query(max_length=80)], offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        subject = cases.record(conn, org, kind, reference)
        if relationship not in RELATIONSHIPS or (relationship == "customers" and kind == "customers"):
            raise HTTPException(400, "Unsupported record relationship.")
        query = queries.related_query(org, kind, subject, relationship)
        return wire(queries.page(conn, query, offset, limit))


@router.get("/imports")
def imports(request: Request, org: OrganizationID, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        batches, activity = metadata.tables["data_imports"], metadata.tables["import_batch_events"]
        statement = sa.select(batches, activity.c.source_type, activity.c.occurred_at).outerjoin(activity).where(
            batches.c.organization_id == org).order_by(activity.c.occurred_at.desc().nulls_last(),
                                                       batches.c.reference)
        return wire({**queries.page(conn, statement, offset, limit), "sources": sorted(SUPPORTED_SOURCES)})


@router.get("/imports/errors")
def import_errors(request: Request, org: OrganizationID, reference: Reference, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org) as (conn, _):
        errors, query = queries.scoped_rows("import_validation_errors", org)
        return wire(queries.page(conn, query.where(errors.c.batch_ref == reference)
                                 .order_by(errors.c.source_row, errors.c.reference), offset, limit))


@router.get("/imports/quality")
def quality(request: Request, org: OrganizationID):
    with scoped(request, org) as (conn, _):
        lines, allocations = metadata.tables["invoice_lines"], metadata.tables["payment_allocations"]
        batches, statement = queries.scoped_rows("data_imports", org)
        counts = dict(conn.execute(statement.with_only_columns(batches.c.status, sa.func.count())
                                   .group_by(batches.c.status)).all())
        return wire({
            "batch_counts": counts,
            "invoice_lines": _balance_control(conn, org, metadata.tables["invoices"], lines, lines.c.invoice_ref),
            "payment_allocations": _balance_control(conn, org, metadata.tables["payments"], allocations, allocations.c.payment_ref),
        })


def ingest(request, org, data):
    try:
        original = base64.b64decode(data.content, validate=True)
    except (ValueError, binascii.Error):
        raise HTTPException(422, "Invalid file encoding.") from None
    if len(original) > MAX_BYTES:
        raise HTTPException(413, "File is too large.")
    if data.table not in SUPPORTED_SOURCES or any(not key or not value or len(key) > 128 or len(value) > 128
                                                 for key, value in data.mapping.items()):
        raise HTTPException(422, "Choose a valid source and column mapping.")
    actor = None

    def authorize(conn):
        nonlocal actor
        actor = require_member(conn, request, org, write=True)

    def log_result(conn, reference, accepted):
        audit(conn, org, actor["id"], "import_accepted" if accepted else "import_rejected",
              {"reference": reference, "source": data.table})

    try:
        return _import_file(get_engine(), org, data.table, data.filename, original, dry_run=not data.confirm,
                            column_mapping=data.mapping, authorize=authorize, on_result=log_result,
                            actor_kind="trusted_operator")
    except (ValueError, sa.exc.DataError, sa.exc.IntegrityError) as error:
        errors = ([{"row": entry.source_row, "code": entry.code} for entry in error.row_errors]
                  if isinstance(error, SourceValidationError) else
                  [{"row": getattr(error, "import_row", 1), "code": "source_constraints"}])
        raise HTTPException(422, {"message": "The file did not pass validation.", "errors": errors,
                                  "reference": getattr(error, "import_reference", None)}) from None


@router.post("/imports")
async def upload(request: Request, org: OrganizationID):
    def can_upload():
        with scoped(request, org) as (_, actor):
            if actor["role"] != "owner":
                raise HTTPException(403, "Organization owner permission is required.")

    # Authorize before reading a potentially large request body.
    await run_in_threadpool(can_upload)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > (MAX_BYTES + 2) // 3 * 4 + 32768:
            raise HTTPException(413, "File is too large.")
        body.extend(chunk)
    try:
        data = ImportInput.model_validate_json(body)
    except ValidationError:
        raise HTTPException(422, "Check the file, source type and mapping.") from None
    return await run_in_threadpool(ingest, request, org, data)


ReportID = Annotated[str, Path(pattern=r"^[a-f0-9]{32}$")]


class ReportInput(Input):
    basis: Literal["current", "historical"] | None = None
    run_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    comparison_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")
    finding_id: str | None = Field(default=None, pattern=r"^[a-f0-9]{64}$")


def report_payload(conn, org, report_id):
    result = conn.scalar(sa.select(reports.c.payload).where(
        reports.c.organization_id == org, reports.c.id == report_id))
    if result is None:
        raise HTTPException(404, "Report not found.")
    result.setdefault("audit", [])
    return result


@router.post("/reports", status_code=201)
def create_report(request: Request, org: OrganizationID, data: ReportInput):
    if data.basis == "historical" and not data.run_id:
        raise HTTPException(422, "Choose a detection run for a historical report.")
    with scoped(request, org, write=True, reporting_request=True) as (conn, actor):
        exceptions = []
        if not data.run_id or data.basis == "current":
            after = 0
            for _ in range(reporting.MAX_ROWS // reconciliation.BATCH_LIMIT):
                batch = reconciliation.review_batch(conn, org, after=after, actor=actor["id"])
                exceptions.extend(row for row in batch["items"] if row["status"] == "unresolved" or "warning" in row)
                after = batch["next_after"]
                if after is None:
                    break
            else:
                raise HTTPException(413, "Too many settlements to reconcile in one report.")
        created = now()
        name = conn.scalar(sa.select(organizations.c.name).where(organizations.c.id == org))
        payload = wire(reporting.report(conn, org, name, **data.model_dump(), created=created))
        payload["recovery_exceptions"] = wire(exceptions)
        if len(json.dumps(payload, ensure_ascii=False).encode("utf-8")) > reporting.MAX_BYTES:
            raise HTTPException(413, "The report exceeds the size limit. Select a smaller scope.")
        report_id = uuid4().hex
        payload["id"] = report_id
        conn.execute(sa.insert(reports).values(id=report_id, organization_id=org, actor_id=actor["id"],
                                               created_at=created, payload=payload))
        audit(conn, org, actor["id"], "report_created", {"report_id": report_id, "basis": payload["basis"]})
        return {"id": report_id}


@router.get("/reports")
def report_index(request: Request, org: OrganizationID, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org, reporting_request=True) as (conn, _):
        statement = sa.select(reports.c.id, reports.c.created_at,
                              reports.c.payload["basis"].as_string().label("basis"),
                              reports.c.payload["scope"].as_string().label("scope")).where(
            reports.c.organization_id == org).order_by(reports.c.created_at.desc(), reports.c.id.desc())
        return wire(queries.page(conn, statement, offset, limit))


@router.get("/reports/{report_id}")
def read_report(request: Request, org: OrganizationID, report_id: ReportID,
                section: Literal["findings", "confirmations", "settlements", "audit"] = "findings",
                offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org, reporting_request=True) as (conn, _):
        payload = report_payload(conn, org, report_id)
        sections = {key: payload.pop(key) for key in ("findings", "confirmations", "settlements", "audit")}
        rows = sections[section]
        return {**payload, "counts": {key: len(value) for key, value in sections.items()},
                "items": rows[offset:offset+limit],
                "next_offset": offset + limit if len(rows) > offset + limit else None}


@router.get("/audit")
def workspace_audit(request: Request, org: OrganizationID, offset: Offset = 0, limit: Limit = 25):
    with scoped(request, org, reporting_request=True) as (conn, _):
        return wire(queries.page(conn, queries.activity_query(org), offset, limit))


@router.get("/reports/{report_id}/download")
def download_report(request: Request, org: OrganizationID, report_id: ReportID,
                    format: Literal["csv", "pdf"],
                    kind: Literal["executive", "findings", "dossier", "recovery"]):
    with scoped(request, org, reporting_request=True) as (conn, actor):
        payload = report_payload(conn, org, report_id)
        if (kind == "dossier") != (payload["scope"] == "dossier"):
            raise HTTPException(422, "Choose an export that matches the report scope.")
        render = report_exports.render_csv if format == "csv" else report_exports.render_pdf
        content = render(payload, kind)
        if len(content) > 10 * 1024 * 1024:
            raise HTTPException(413, "The export exceeds the file size limit.")
        audit(conn, org, actor["id"], "report_exported", {"report_id": report_id, "format": format, "kind": kind})
    media_type = "text/csv" if format == "csv" else "application/pdf"
    return Response(content, media_type=media_type, headers={
        "Content-Disposition": f'attachment; filename="invisible-revenue-{kind}-{report_id}.{format}"',
        "X-Content-Type-Options": "nosniff",
    })


class ReconcileInput(Input):
    after: int = Field(default=0, ge=0, le=2147483647)


@router.get("/reconciliation")
def reconciliation_preview(request: Request, org: OrganizationID, after: Annotated[int, Query(ge=0, le=2147483647)] = 0):
    with scoped(request, org, reporting_request=True) as (conn, _):
        return wire(reconciliation.review_batch(conn, org, after=after))


@router.post("/reconciliation")
def reconcile_recovery(request: Request, org: OrganizationID, data: ReconcileInput):
    with scoped(request, org, write=True, reporting_request=True) as (conn, actor):
        return wire(reconciliation.review_batch(conn, org, after=data.after, actor=actor["id"]))
