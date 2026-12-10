"""Interactive financial workflow against persisted source rows and decisions."""
import base64
import csv
import io
from decimal import Decimal
from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import select, update
from sqlalchemy.exc import OperationalError

from app.identity import now
from app.identity_schema import accounts, memberships
from app.phase3_generate import generate
from test_identity import client, identity_engine, register


def organization(browser):
    body, _ = register(browser)
    response = browser.post("/identity/organizations", json={"name": "North archive fixture"})
    assert response.status_code == 201
    return body, response.json()["id"]


def test_workspace_lifecycle(identity_engine, tmp_path, monkeypatch):
    from app.workspace import api
    monkeypatch.setattr(api, "get_engine", lambda: identity_engine)
    owner, outsider = client(), client()
    credentials, org = organization(owner)
    _, other_org = organization(outsider)
    root = f"/workspace/organizations/{org}"
    assert client().get(root + "/overview").status_code == 401
    assert outsider.get(root + "/overview").status_code == 404
    assert outsider.post(root + "/runs", json={"as_of": "2025-12-31"}).status_code == 404
    assert owner.get(root + "/overview").json()["run"] is None
    assert owner.get(root + "/overview").headers["Cache-Control"] == "private, no-store"
    assert client().post(root + "/imports", json={}).status_code == 401
    assert outsider.post(root + "/imports", json={}).status_code == 404
    assert owner.post(root + "/imports", headers={"Origin": "https://foreign.invalid"}, json={}).status_code == 403
    assert owner.post(root + "/imports", headers={"Content-Type": "text/plain"}, content="{}").status_code == 415
    assert owner.post(root + "/imports", content=b"x" * ((api.MAX_BYTES + 2) // 3 * 4 + 32769)).status_code == 413
    invalid = owner.post(root + "/imports", json={"table": "customers", "filename": "input.csv", "content": "!"})
    assert invalid.status_code == 422 and invalid.headers["Cache-Control"] == "private, no-store"


    def upload(table, content, commit=True, mapping=None, expected=200):
        response = owner.post(root + "/imports", json={
            "table": table, "filename": table + ".csv", "content": base64.b64encode(content).decode(),
            "confirm": True if commit else None, "mapping": mapping or {},
        })
        assert response.status_code == expected, response.text
        return response.json()

    malformed = b"Customer No,Name\n,Empty\n"
    rejected = upload("customers", malformed, mapping={"Customer No": "reference", "Name": "name"}, expected=422)
    rejected_details = rejected["detail"]
    assert rejected_details["errors"][0]["row"] == 2
    history = owner.get(root + "/imports/errors", params={"reference": rejected_details["reference"]})
    assert history.json()["items"][0]["source_row"] == 2
    counts, _ = generate(tmp_path, customers=2, contracts=3)
    data = (tmp_path / "customers.csv").read_bytes().replace(b"reference,name", b"Customer,Name", 1)
    mapping = {"Customer": "reference", "Name": "name"}
    assert upload("customers", data, False, mapping)["accepted"] == 2
    assert not owner.get(root + "/records").json()["items"]
    assert upload("customers", data, True, mapping)["accepted"] == 2
    assert upload("customers", data, True, mapping)["duplicate"]
    for name in counts:
        if name != "customers":
            upload(name, (tmp_path / f"{name}.csv").read_bytes())
    run = owner.post(root + "/runs", json={"as_of": "2025-12-31"})
    assert run.status_code == 200, run.text
    assert run.json()["summary"]["finding_count"] == 4
    assert run.json()["status"] == "completed"
    assert owner.post(root + "/runs", json={"as_of": "2025-12-31"}).json()["reused"]
    assert outsider.get(f"/workspace/organizations/{other_org}/findings",
        params={"run": run.json()["run_id"]}).status_code == 404
    grid = owner.get(root + "/findings", params={"limit": 1}).json()
    assert len(grid["items"]) == 1 and grid["next_offset"] == 1
    assert owner.get(root + "/findings", params={"offset": 1, "limit": 1}).json()["items"] != grid["items"]
    for literal in ("K0000%03", "K0000_03", "K0000'03"):
        assert owner.get(root + "/findings", params={"search": literal}).json()["items"] == []


    frozen_id = owner.post(root + "/reports", json={}).json()["id"]
    frozen_path = root + "/reports/" + frozen_id
    frozen = owner.get(frozen_path).json()
    assert frozen["counts"]["findings"] == 4
    assert frozen["totals"]["verified_recovery"] == "0.00"
    assert outsider.get(frozen_path).status_code == 404
    assert outsider.get(f"/workspace/organizations/{other_org}/reports/{frozen_id}").status_code == 404
    assert outsider.get(root + "/audit").status_code == 404
    assert owner.post(root + "/reports", json={"basis": "historical"}).status_code == 422
    assert owner.get(frozen_path, params={"limit": 101}).status_code == 422
    assert client().get(frozen_path).status_code == 401
    assert owner.get(frozen_path, params={"limit": 1}).json()["next_offset"] == 1
    with monkeypatch.context() as patch:
        patch.setattr(api.reporting, "MAX_ROWS", 2)
        assert owner.post(root + "/reports", json={"run_id": run.json()["run_id"]}).status_code == 413

    def unavailable_engine():
        raise OperationalError(None, None, RuntimeError("private connection detail"))

    with monkeypatch.context() as patch:
        patch.setattr(api, "get_engine", unavailable_engine)
        unavailable = owner.get(frozen_path)
        assert unavailable.status_code == 503
        assert "private connection detail" not in unavailable.text


    [item] = owner.get(root + "/findings", params={"module": "A", "search": "K0000-03"}).json()["items"]
    case = root + "/findings/" + item["finding_id"]
    dossier = owner.get(case).json()
    assert dossier["related"]["contract"]["reference"] == "K0000"
    assert outsider.get(case).status_code == 404
    assert owner.get(root + "/records/related", params={
        "kind": "contracts", "reference": "K0000", "relationship": "service_deliveries",
    }).json()["items"]
    assert owner.post(case + "/transition", json={"status": "confirmed", "reason": "Reviewed"}).status_code == 409
    assert owner.post(case + "/transition", json={"status": "in_review", "reason": "Inspect the agreement"}).status_code == 200
    assert owner.post(case + "/notes", json={"text": "Delivery did not have an original invoice."}).status_code == 200
    assert owner.post(case + "/evidence-review", json={
        "run_id": run.json()["run_id"], "source": "billing_schedules", "reference": "K0000-03",
        "text": "Confirmed source schedule from accepted import.",
    }).status_code == 200
    assert owner.post(case + "/transition", json={
        "status": "confirmed", "reason": "Verified delivery and billing schedule",
        "run_id": run.json()["run_id"], "confirmed_amount": "150.00",
    }).status_code == 200
    assert owner.get(root + "/overview").json()["verified_recovery"] == "0.00"
    assert owner.post(case + "/recoveries", json={
        "correction_id": 1, "allocation_ref": "NONE", "attestation": "Payment was received",
    }).status_code == 422

    day = now().date().isoformat()
    tomorrow = (now().date() + timedelta(days=1)).isoformat()
    upload("invoices", f"reference,contract_ref,amount,recorded_on,status,currency\nCOR-1,K0000,150,{day},issued,MYR\n".encode())
    upload("invoice_lines", f"reference,invoice_ref,schedule_ref,amount,recorded_on,status,currency\nCOR-L,COR-1,K0000-03,150,{day},issued,MYR\n".encode())
    upload("invoice_lines", f"reference,invoice_ref,schedule_ref,amount,recorded_on,status,currency\nCOR-L-FUTURE,COR-1,K0000-03,1,{tomorrow},issued,MYR\n".encode())
    action = owner.post(case + "/corrections", json={"description": "Issued a corrective invoice", "invoice_ref": "COR-1"})
    assert action.status_code == 201, action.text
    assert owner.get(root + "/recoveries").json()["verified_amount"] == "0.00"
    upload("payments", f"reference,customer_ref,amount,recorded_on,status,currency\nCOR-P,C0000,150,{day},received,MYR\n".encode())
    upload("payment_allocations", f"reference,payment_ref,invoice_ref,amount,recorded_on,status,currency\nCOR-A,COR-P,COR-1,150,{day},allocated,MYR\n".encode())
    upload("refunds", f"reference,payment_ref,amount,recorded_on,status,currency\nRF-FUTURE,COR-P,150,{tomorrow},posted,MYR\n".encode())
    recovery = {"correction_id": action.json()["id"], "allocation_ref": "COR-A",
                "attestation": "Matched the received cash to the corrective invoice."}
    result = owner.post(case + "/recoveries", json=recovery)
    assert result.status_code == 201, result.text
    assert result.json()["verified_amount"] == "150.00"
    assert owner.post(case + "/recoveries", json=recovery).status_code == 409
    assert owner.get(root + "/overview").json()["verified_recovery"] == "150.00"
    upload("invoices", f"reference,contract_ref,amount,recorded_on,status,currency\nCOR-2,K0000,1,{day},issued,MYR\n".encode())
    upload("invoice_lines", f"reference,invoice_ref,schedule_ref,amount,recorded_on,status,currency\nCOR-L2,COR-2,K0000-03,1,{day},issued,MYR\n".encode())
    action_two = owner.post(case + "/corrections", json={"description": "New billing record", "invoice_ref": "COR-2"})
    assert action_two.status_code == 201
    upload("payments", f"reference,customer_ref,amount,recorded_on,status,currency\nCOR-P2,C0000,1,{day},received,MYR\n".encode())
    upload("payment_allocations", f"reference,payment_ref,invoice_ref,amount,recorded_on,status,currency\nCOR-A2,COR-P2,COR-2,1,{day},allocated,MYR\n".encode())
    excessive = owner.post(case + "/recoveries", json={**recovery, "correction_id": action_two.json()["id"],
                                                        "allocation_ref": "COR-A2"})
    assert excessive.status_code == 422 and "remaining confirmed amount" in excessive.text
    assert owner.get(root + "/overview").json()["verified_recovery"] == "150.00"
    history = owner.get(case + "/history").json()["items"]
    assert sum(event["action"] == "recovery_verified" for event in history) == 1
    assert owner.post(case + "/transition", json={"status": "closed", "reason": "Received corrective cash."}).status_code == 200
    newer = owner.post(root + "/runs", json={"as_of": "2025-12-31", "payment_grace_days": 31}).json()
    assert newer["run_id"] != run.json()["run_id"]
    assert owner.get(case).json()["case"]["investigation_status"] == "closed"

    # A later partial invoice changes the detector family from A to B.
    # The existing confirmation still owns the billing schedule.
    later = owner.post(root + "/runs", json={"as_of": day})
    assert later.status_code == 200, later.text
    [overlap] = owner.get(root + "/findings", params={"module": "B", "search": "K0000-03"}).json()["items"]
    assert overlap["suspected_exposure"] != "0.00"
    other_case = root + "/findings/" + overlap["finding_id"]
    assert owner.post(other_case + "/transition", json={"status": "in_review", "reason": "Later billing observation"}).status_code == 200
    overlap_denied = owner.post(other_case + "/transition", json={
        "status": "confirmed", "reason": "Review later observation",
        "run_id": later.json()["run_id"], "confirmed_amount": "10.00",
    })
    assert overlap_denied.status_code == 409 and "already supports confirmed exposure" in overlap_denied.text
    result = owner.get(root + "/overview").json()
    assert result["confirmed_exposure"] == "150.00"
    [confirmed] = owner.get(root + "/findings", params={"scope": "confirmed"}).json()["items"]
    assert confirmed["finding_id"] == case.rsplit("/", 1)[-1]
    assert confirmed["run_id"] == run.json()["run_id"]
    assert confirmed["confirmed_amount"] == "150.00"
    assert confirmed["investigation_status"] == "closed"
    assert overlap["finding_id"] not in {row["finding_id"] for row in result["priority_findings"]}

    assert owner.get(frozen_path).json() == frozen
    old_id = owner.post(root + "/reports", json={"run_id": run.json()["run_id"]}).json()["id"]
    old = owner.get(root + "/reports/" + old_id).json()
    assert old["totals"] == frozen["totals"]
    current_id = owner.post(root + "/reports", json={"comparison_id": run.json()["run_id"]}).json()["id"]
    current = owner.get(root + "/reports/" + current_id).json()
    assert current["totals"]["verified_recovery"] == "150.00"
    assert current["comparison"]["run_id"] == run.json()["run_id"]
    assert current["totals"]["remaining_recoverable"] == "0.00"

    csv_path = root + "/reports/" + current_id + "/download"
    file = owner.get(csv_path, params={"kind": "findings", "format": "csv"})
    assert file.status_code == 200
    assert file.headers["Cache-Control"] == "private, no-store"
    rows = list(csv.DictReader(io.StringIO(file.text)))
    assert sum(Decimal(row["suspected_exposure_myr"]) for row in rows) == Decimal(current["totals"]["suspected_exposure"])
    assert rows[0]["source_sha256"] == later.json()["source_sha256"]
    assert owner.get(csv_path, params={"kind": "findings", "format": "csv"}).content == file.content
    assert outsider.get(f"/workspace/organizations/{other_org}/reports/{current_id}/download",
                        params={"kind": "findings", "format": "csv"}).status_code == 404
    for kind in ("executive", "findings", "recovery"):
        pdf = owner.get(csv_path, params={"kind": kind, "format": "pdf"})
        assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF-"), pdf.text
        if kind == "executive":
            assert owner.get(csv_path, params={"kind": kind, "format": "pdf"}).content == pdf.content
    dossier_id = owner.post(root + "/reports", json={"finding_id": confirmed["finding_id"],
        "run_id": run.json()["run_id"], "basis": "current"}).json()["id"]
    assert owner.get(root + "/reports/" + dossier_id + "/download",
                     params={"kind": "dossier", "format": "pdf"}).content.startswith(b"%PDF-")
    assert any(event["action"] == "report_exported" for event in owner.get(root + "/audit").json()["items"])

    upload("refunds", f"reference,payment_ref,amount,recorded_on,status,currency\nRF-PENDING,COR-P,30,{day},pending,MYR\n".encode())
    [pending] = owner.get(root + "/reconciliation").json()["items"]
    assert pending["status"] == "unresolved" and pending["pending_amount"] == "0.00"
    upload("refunds", f"reference,payment_ref,amount,recorded_on,status,currency\nRF-POSTED,COR-P,40,{day},posted,MYR\n".encode())
    upload("payment_allocations", f"reference,payment_ref,invoice_ref,amount,recorded_on,status,currency\nSHARED,COR-P,COR-2,1,{day},allocated,MYR\n".encode())
    [ambiguous] = owner.post(root + "/reconciliation", json={}).json()["items"]
    assert ambiguous["reason"] == "shared_receipt_refund" and ambiguous["deducted"] == "0.00"
    from app.workspace.schema import metadata
    allocations = metadata.tables["payment_allocations"]
    with identity_engine.begin() as conn:
        conn.execute(update(allocations).where(allocations.c.organization_id == org,
            allocations.c.reference == "SHARED").values(status="voided"))

    def reconcile(_):
        return owner.post(root + "/reconciliation", json={}).json()["items"][0]

    with ThreadPoolExecutor(2) as pool:
        concurrent = list(pool.map(reconcile, range(2)))
    assert sum(row["status"] == "adjusted" for row in concurrent) == 1
    assert all(row["deducted"] == "40.00" for row in concurrent)
    [retried] = owner.post(root + "/reconciliation", json={}).json()["items"]
    assert retried["pending_amount"] == "0.00" and retried["deducted"] == "40.00"
    assert owner.get(root + "/overview").json()["verified_recovery"] == "110.00"
    assert owner.get(root + "/reports/" + current_id).json()["totals"]["verified_recovery"] == "150.00"
    after_refund = owner.post(root + "/reports", json={}).json()["id"]
    assert owner.get(root + "/reports/" + after_refund).json()["totals"]["verified_recovery"] == "110.00"
    assert sum(event["action"] == "recovery_adjusted" for event in owner.get(root + "/audit").json()["items"]) == 1

    execute = api.execute_detection

    def interrupted_run(conn, organization_id, policy):
        execute(conn, organization_id, policy)
        raise RuntimeError("Simulated interruption after writing results")

    with monkeypatch.context() as patch:
        patch.setattr(api, "execute_detection", interrupted_run)
        assert owner.post(root + "/runs", json={"as_of": day, "discount_limit_bps": 20}).status_code == 500
    after_failure = owner.get(root + "/runs").json()
    assert all(row["parameters"]["discount_limit_bps"] != 20 for row in after_failure["items"])
    [failure] = after_failure["recent_failures"]
    assert failure["detail"]["status"] == "failed" and failure["detail"]["discount_limit_bps"] == 20
    assert owner.get(root + "/overview").json()["run"]["run_id"] == later.json()["run_id"]

    # Simulate a source-system void recorded against the existing allocation reference.
    with identity_engine.begin() as conn:
        conn.execute(update(allocations).where(allocations.c.organization_id == org,
            allocations.c.reference == "COR-A").values(status="voided"))
    assert owner.post(root + "/reconciliation", json={}).json()["items"][0]["deducted"] == "150.00"
    assert owner.get(root + "/overview").json()["verified_recovery"] == "0.00"

    with identity_engine.begin() as conn:
        ident = conn.scalar(select(accounts.c.id).where(accounts.c.email == credentials["email"]))
        conn.execute(update(memberships).where(memberships.c.organization_id == org,
                                               memberships.c.account_id == ident).values(role="member"))
    assert owner.get(case).status_code == 200
    assert owner.post(case + "/notes", json={"text": "Unauthorized role"}).status_code == 403
    assert owner.post(root + "/runs", json={"as_of": "2025-12-31"}).status_code == 403

    assert owner.get(frozen_path).status_code == 200
    assert owner.post(root + "/reports", json={}).status_code == 403
    assert owner.post(root + "/reconciliation", json={}).status_code == 403
    assert owner.post(root + "/imports", json={}).status_code == 403
    assert owner.get(csv_path, params={"kind": "findings", "format": "csv"}).status_code == 200
