"""Real browser acceptance for the authenticated financial workspace."""

import base64
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "backend"))
from app.phase3_generate import generate

base = os.getenv("FOUNDATION_BASE_URL", "http://localhost:3000")
directory = Path("docs/design/screenshots")
directory.mkdir(parents=True, exist_ok=True)
expect.set_options(timeout=20000)

with sync_playwright() as playwright, TemporaryDirectory() as fixture_directory:
    root = Path(fixture_directory)
    counts, _ = generate(root, customers=2, contracts=3)
    browser = playwright.chromium.launch(executable_path=os.getenv("SHOWCASE_CHROMIUM"))
    page = browser.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(f"{base}/workspace")
    expect(page).to_have_url(f"{base}/login")
    page.get_by_role("link", name="Create an account").click()
    expect(page.get_by_role("heading", name="Create your account")).to_be_visible()
    register = page.get_by_role("button", name="Create account")
    expect(register).to_be_enabled()
    page.get_by_label("Email address").fill(f"synthetic-reviewer-{uuid4().hex[:8]}@example.invalid")
    page.get_by_label("Password").fill(f"Disposable archive fixture {uuid4().hex}")
    register.click()
    expect(page).to_have_url(f"{base}/onboarding")
    page.get_by_label("Organization name").fill("North Archive · Synthetic demonstration")
    page.get_by_role("button", name="Create organization").click()
    expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
    expect(page.get_by_text("No completed detection run")).to_be_visible()
    workspace = page.url
    org = workspace.rstrip("/").split("/")[-1]
    assert org.isdecimal()

    def capture(name, viewport="desktop"):
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        page.screenshot(path=str(directory / f"phase7-{name}-{viewport}.png"), full_page=True, animations="disabled")

    def upload(table, content):
        result = page.request.post(f"{base}/api/financial/{org}/imports", headers={"Origin": base}, data={
            "table": table, "filename": f"{table}.csv", "content": base64.b64encode(content).decode(), "confirm": True,
        })
        assert result.status == 200, f"{table}: HTTP {result.status}"
        assert not result.json()["duplicate"]
        return result.json()["accepted"]

    page.get_by_role("link", name="Data imports", exact=True).click()
    expect(page.get_by_role("heading", name="Data imports")).to_be_visible()
    page.get_by_label("Financial source").select_option("customers")
    page.get_by_label("CSV or Excel file").set_input_files(str(root / "customers.csv"))
    page.get_by_role("button", name="Validate file").click()
    expect(page.get_by_text("Preview passed. 2 rows can be imported.")).to_be_visible()
    page.get_by_role("button", name="Confirm import").click()
    expect(page.get_by_text("2 rows imported.")).to_be_visible()
    for table, size in counts.items():
        if table != "customers":
            assert upload(table, (root / f"{table}.csv").read_bytes()) == size
    page.reload()
    expect(page.get_by_text("service_deliveries.csv", exact=True)).to_be_visible()
    capture("imports")

    page.get_by_role("link", name="Detection rules", exact=True).click()
    page.get_by_label("Reporting date").fill("2025-12-31")
    page.get_by_role("button", name="Run detection").click()
    expect(page.get_by_text("Detection run complete.")).to_be_visible()
    expect(page.get_by_text("2025-12-31 · Completed · 4 findings")).to_be_visible()
    capture("detection")

    page.get_by_role("link", name="Executive overview", exact=True).click()
    expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
    expect(page.get_by_text("No completed detection run")).not_to_be_visible()
    capture("overview")
    page.get_by_role("link", name="Findings register", exact=True).click()
    expect(page.get_by_role("heading", name="Findings register")).to_be_visible()
    capture("findings")
    page.get_by_label("Module").select_option("A")
    page.get_by_role("button", name="Apply filters").click()
    expect(page.get_by_role("link", name="Unbilled services")).to_have_count(1)
    page.get_by_role("link", name="Unbilled services").click()
    expect(page.get_by_role("heading", name="Revenue Evidence Dossier")).to_be_visible()
    expect(page.get_by_role("navigation", name="Case evidence")).to_be_visible()
    case_url = page.url
    page.get_by_label("Decision reason").fill("Review the service completion and billing terms.")
    with page.expect_response(lambda response: response.url.endswith("/transition") and response.request.method == "POST") as in_review:
        page.get_by_role("button", name="Record decision").click()
    assert in_review.value.status == 200
    expect(page.locator('select[name="status"] option[value="confirmed"]')).to_have_count(1)
    page.get_by_label("Next status").select_option("confirmed")
    page.get_by_label("Confirmed amount in MYR (for confirmation)").fill("150.00")
    page.get_by_label("Decision reason").fill("Confirmed supported exposure against the service and contract.")
    with page.expect_response(lambda response: response.url.endswith("/transition") and response.request.method == "POST") as confirmation:
        page.get_by_role("button", name="Record decision").click()
    assert confirmation.value.status == 200
    expect(page.get_by_text("Corrective action", exact=True)).to_be_visible()
    day = datetime.now(timezone.utc).date().isoformat()
    upload("invoices", f"reference,contract_ref,amount,recorded_on,status,currency\nDEMO-COR,K0000,150,{day},issued,MYR\n".encode())
    upload("invoice_lines", f"reference,invoice_ref,schedule_ref,amount,recorded_on,status,currency\nDEMO-COR-L,DEMO-COR,K0000-03,150,{day},issued,MYR\n".encode())
    page.get_by_text("Corrective action", exact=True).click()
    page.get_by_label("Action taken").fill("Corrective invoice issued for the completed service.")
    page.get_by_label("Corrective invoice reference (optional)").fill("DEMO-COR")
    page.get_by_role("button", name="Record corrective action").click()
    expect(page.locator("summary").filter(has_text="Verify recovery")).to_be_visible()
    upload("payments", f"reference,customer_ref,amount,recorded_on,status,currency\nDEMO-RC,C0000,150,{day},received,MYR\n".encode())
    upload("payment_allocations", f"reference,payment_ref,invoice_ref,amount,recorded_on,status,currency\nDEMO-AL,DEMO-RC,DEMO-COR,150,{day},allocated,MYR\n".encode())
    page.locator("summary").filter(has_text="Verify recovery").click()
    page.get_by_label("Payment allocation reference").fill("DEMO-AL")
    page.get_by_label("Settlement verification notes").fill("Reviewed receipt and matched it to the corrective invoice.")
    page.get_by_role("button", name="Verify recovery").click()
    expect(page.get_by_text("Recovery verified from the payment allocation.")).to_be_visible()
    capture("dossier")

    page.get_by_role("link", name="Executive overview", exact=True).click()
    page.get_by_role("link", name="Confirmed leakage", exact=True).click()
    expect(page.get_by_role("columnheader", name="Confirmed amount")).to_be_visible()
    expect(page.get_by_role("row").filter(has_text="K0000-03")).to_contain_text("MYR 150.00")
    page.get_by_role("link", name="Unbilled services").click()
    expect(page).to_have_url(case_url)

    page.get_by_role("link", name="Recovery", exact=True).click()
    expect(page.get_by_role("heading", name="Verified settlement register")).to_be_visible()
    expect(page.get_by_role("link", name=re.compile("DEMO-AL"))).to_be_visible()
    capture("recovery")
    page.get_by_role("link", name="Financial records", exact=True).click()
    expect(page.get_by_role("heading", name="Customers", exact=True)).to_be_visible()
    capture("records")

    page.set_viewport_size({"width": 390, "height": 844})
    page.goto(case_url)
    expect(page.get_by_role("heading", name="Revenue Evidence Dossier")).to_be_visible()
    capture("dossier", "mobile")
    page.get_by_role("link", name="Executive overview", exact=True).focus()
    page.keyboard.press("Tab")
    page.get_by_role("link", name="Executive overview", exact=True).focus()
    assert page.get_by_role("link", name="Executive overview", exact=True).evaluate(
        "e => getComputedStyle(e).outlineStyle !== 'none'")
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
    capture("overview", "mobile")
    page.set_viewport_size({"width": 1440, "height": 1000})
    page.get_by_role("link", name="Reports", exact=True).click()
    expect(page.get_by_role("heading", name="Save a financial report")).to_be_visible()
    page.screenshot(path=directory / "phase8-report-index-desktop.png", full_page=True)
    page.get_by_role("button", name="Save report").click()
    expect(page.get_by_role("heading", name="Current financial report")).to_be_visible()
    expect(page.get_by_text("MYR 150.00", exact=True).first).to_be_visible()
    report_url = page.url
    page.screenshot(path=directory / "phase8-report-desktop.png", full_page=True)
    for name, suffix in (("Executive report PDF", ".pdf"), ("Investigation findings CSV", ".csv")):
        with page.expect_download() as downloaded:
            page.get_by_role("link", name=name, exact=True).click()
        saved = downloaded.value
        assert saved.suggested_filename.endswith(suffix)
        content = saved.path().read_bytes()
        assert content.startswith(b"%PDF-") if suffix == ".pdf" else b"source_sha256" in content
        output_dir = os.getenv("PHASE8_PDF_CHECK_DIR")
        if output_dir and suffix == ".pdf":
            saved.save_as(Path(output_dir) / "executive.pdf")
    for width, height, device in ((768,900,"tablet"), (390,844,"mobile")):
        page.set_viewport_size({"width": width, "height": height})
        page.goto(report_url)
        expect(page.get_by_role("heading", name="Download report")).to_be_visible()
        assert page.locator("body").evaluate("(e) => e.scrollWidth <= window.innerWidth + 2")
        page.screenshot(path=directory / f"phase8-report-{device}.png", full_page=True)
    page.get_by_role("link", name="Audit history", exact=True).click()
    expect(page.get_by_role("heading", name="Organization activity")).to_be_visible()
    expect(page.get_by_text("Report exported", exact=True)).to_have_count(2)
    page.screenshot(path=directory / "phase8-audit-mobile.png", full_page=True)
    print("PHASE8_BROWSER=report snapshot, CSV and PDF downloads, audited exports, desktop/tablet/mobile")
    assert not errors, errors
    browser.close()
print("PHASE7_BROWSER=" + json.dumps({"imports": "confirmed", "findings": 4, "verified_recovery_myr": "150.00",
                                     "desktop": "1440x1000", "mobile": "390x844"}))
