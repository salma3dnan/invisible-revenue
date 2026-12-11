"""Exercise the public demo through Caddy with clean browser contexts."""

import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

BASE = os.environ["FOUNDATION_BASE_URL"]
AXE = os.getenv("PHASE9_AXE_PATH")
SCREENSHOTS = Path(os.environ["IR_SCREENSHOT_DIRECTORY"])
SCREENSHOTS.mkdir(parents=True, exist_ok=True)


def capture(page, name):
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 2"), name
    if AXE:
        page.add_script_tag(path=AXE)
        violations = page.evaluate("async () => (await axe.run(document)).violations.map(item => item.id)")
        assert not violations, (name, violations)
    page.screenshot(path=SCREENSHOTS / f"public-demo-{name}.png", animations="disabled", full_page=True)


with sync_playwright() as playwright:
    launch = {"executable_path": os.getenv("SHOWCASE_CHROMIUM")}
    hostname = os.getenv("IR_BROWSER_LOOPBACK_HOST")
    if hostname:
        launch["args"] = [f"--host-resolver-rules=MAP {hostname} 127.0.0.1", "--no-proxy-server"]
    browser = playwright.chromium.launch(**launch)
    contexts = []
    for viewport in ({"width": 1440, "height": 900}, {"width": 390, "height": 844}):
        context = browser.new_context(viewport=viewport, ignore_https_errors=bool(hostname))
        contexts.append(context)
        page = context.new_page()
        challenges, private_requests, errors = [], [], []

        def record(response, challenges=challenges, private_requests=private_requests):
            if response.header_value("www-authenticate"):
                challenges.append(response.url)
            if response.url.startswith(f"{BASE}/api/"):
                private_requests.append(response.url)

        page.on("response", record)
        page.on("pageerror", lambda error, errors=errors: errors.append(str(error)))
        assert page.goto(f"{BASE}/").status == 200
        page.get_by_role("link", name="Explore Live Demo").click()
        expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
        expect(page.get_by_text("Public demonstration · Read-only synthetic data")).to_be_visible()
        expect(page.get_by_text("MYR 2,449.06", exact=True)).to_be_visible()
        capture(page, f"overview-{viewport['width']}")
        page.get_by_role("link", name="Findings register").click()
        expect(page.get_by_role("row")).to_have_count(5)
        page.get_by_label("Rule family").select_option("D")
        expect(page.get_by_role("row")).to_have_count(2)
        expect(page.get_by_role("status")).to_have_text("1 finding")
        page.get_by_role("link", name="Payment reconciliation").click()
        expect(page.get_by_role("heading", name="Revenue Evidence Dossier")).to_be_visible()
        page.locator("summary").first.click()
        expect(page.get_by_role("region", name="Source documents").locator("details[open]")).to_have_count(1)
        capture(page, f"dossier-{viewport['width']}")
        page.get_by_role("link", name="Reports").click()
        expect(page.get_by_role("heading", name="Findings by rule family")).to_be_visible()
        expect(page.get_by_text("MYR 75.00", exact=True)).to_be_visible()
        capture(page, f"report-{viewport['width']}")
        assert not context.cookies()
        assert not challenges, challenges
        assert not private_requests, private_requests
        assert not errors, errors
    for context in contexts:
        context.close()
    browser.close()

print("Anonymous desktop/mobile demo, isolated filters, evidence, reports and background requests passed.")
