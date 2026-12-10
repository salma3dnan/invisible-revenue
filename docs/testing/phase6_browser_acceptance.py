"""Exercise real registration, onboarding and sign-in in Chromium."""

import json
import os
import re
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright


base = os.getenv("FOUNDATION_BASE_URL", "http://localhost:3000")
directory = Path("docs/design/screenshots")
directory.mkdir(parents=True, exist_ok=True)
results = []


def capture(page, name, width, height):
    page.evaluate("document.fonts.ready")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
    expect(page.get_by_role("heading", level=1)).to_have_count(1)
    page.screenshot(path=str(directory / f"phase6-{name}-{width}x{height}.png"),
                    full_page=True, animations="disabled")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("SHOWCASE_CHROMIUM"))
    for width, height in ((1440, 900), (768, 900), (390, 844)):
        context = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
        page = context.new_page()
        expect.set_options(timeout=15000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        assert page.goto(f"{base}/").status == 200
        capture(page, "landing", width, height)
        page.get_by_role("link", name="Open workspace").click()
        expect(page).to_have_url(f"{base}/login")
        capture(page, "login", width, height)
        assert "no-store" in page.request.get(f"{base}/api/account/session").headers["cache-control"]
        assert page.request.get(f"{base}/api/account/session").status == 401
        sign_in = page.get_by_role("button", name="Sign in", exact=True)
        expect(sign_in).to_be_enabled()
        page.get_by_label("Email address").fill("missing@example.invalid")
        page.get_by_label("Password").fill("invalid fixture password")
        sign_in.click()
        expect(page.locator("form").get_by_role("alert")).to_contain_text("Email or password is incorrect")
        page.get_by_role("link", name="Create an account").click()
        expect(page.get_by_role("heading", name="Create your account")).to_be_visible()
        email = f"archive-demo-{uuid4().hex[:10]}@example.invalid"
        password = f"Disposable fixture {uuid4().hex}"
        page.get_by_label("Email address").fill(email)
        page.get_by_label("Password").fill(password)
        with page.expect_response(lambda response: response.url.endswith("/api/account/register") and response.request.method == "POST") as registration:
            page.get_by_role("button", name="Create account").click()
        assert registration.value.status == 201
        expect(page).to_have_url(f"{base}/onboarding")
        capture(page, "onboarding", width, height)
        page.get_by_label("Organization name").fill("  ")
        page.get_by_role("button", name="Create organization").click()
        expect(page.locator("form").get_by_role("alert")).to_be_visible()
        page.get_by_label("Organization name").fill("North Archive Demo")
        page.get_by_role("button", name="Create organization").click()
        expect(page).to_have_url(re.compile(re.escape(base) + r"/workspace/[0-9]+$"))
        expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
        expect(page.get_by_text("North Archive Demo · Owner")).to_be_visible()
        expect(page.get_by_text("No completed detection run")).to_be_visible()
        workspace_url = page.url
        page.keyboard.press("Tab")
        page.get_by_role("link", name="Findings register").focus()
        assert page.get_by_role("link", name="Findings register").evaluate(
            "e => getComputedStyle(e).outlineStyle !== 'none'")
        page.keyboard.press("Enter")
        expect(page).to_have_url(re.compile(re.escape(base) + r"/workspace/[0-9]+/findings$"))
        page.goto(workspace_url)
        expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
        capture(page, "workspace", width, height)
        assert "no-store" in page.request.get(f"{base}/workspace").headers["cache-control"]
        cookies = context.cookies()
        cookie = next(c for c in cookies if c["name"] in ("ir_session", "__Host-ir_session"))
        assert cookie["httpOnly"] and cookie["sameSite"] == "Strict"
        page.get_by_text("Account", exact=True).click()
        page.get_by_role("button", name="Sign out", exact=True).click()
        expect(page).to_have_url(f"{base}/login")
        assert not any(c["name"] == cookie["name"] for c in context.cookies())
        page.goto(f"{base}/workspace")
        expect(page).to_have_url(f"{base}/login")
        expect(sign_in).to_be_enabled()
        page.get_by_label("Email address").fill(email)
        page.get_by_label("Password").fill(password)
        with page.expect_response(lambda response: response.url.endswith("/api/account/login") and response.request.method == "POST") as login:
            sign_in.click()
        assert login.value.status == 200, f"Sign-in returned HTTP {login.value.status}"
        expect(page).to_have_url(re.compile(re.escape(base) + r"/workspace/[0-9]+$"))
        expect(page.get_by_role("heading", name="Executive overview")).to_be_visible()
        expect(page.get_by_text("North Archive Demo · Owner")).to_be_visible()
        assert not errors, errors
        results.append({"viewport": f"{width}x{height}", "protected_login_onboarding_logout": "pass"})
        context.close()
    browser.close()

print("PHASE6_BROWSER=" + json.dumps(results))
