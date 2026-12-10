"""Real, non-mocked Phase 2 browser acceptance for the existing Next.js shell.

Run against Docker Compose on localhost; no generated or illustrative screenshots.
"""

import json
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:3000/"
SCREENSHOT_DIR = Path("docs/design/screenshots")
SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)

results = []
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True)
    for label, width, height in (("desktop", 1440, 900), ("mobile", 390, 844)):
        page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
        javascript_errors = []
        console_errors = []
        page.on("pageerror", lambda error: javascript_errors.append(str(error)))
        page.on("console", lambda message: console_errors.append(message.text) if message.type == "error" else None)

        response = page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        assert response is not None and response.status == 200, f"{label}: page not HTTP 200"
        page.locator("h1").wait_for(timeout=30000)
        page.wait_for_load_state("load")
        connectivity = page.evaluate("""async () => {
          const response = await fetch('/api/health', { cache: 'no-store' });
          return { status: response.status, data: await response.json() };
        }""")
        assert connectivity["status"] == 200, f"{label}: frontend/backend health proxy {connectivity}"
        assert connectivity["data"]["status"] == "ok", f"{label}: backend health payload {connectivity}"

        page.evaluate("document.fonts.ready")
        assert page.locator("main").count() == 1, f"{label}: missing main landmark"
        assert page.locator("header").count() == 1, f"{label}: missing header"
        assert page.locator("footer").count() == 1, f"{label}: missing footer"
        assert page.locator("h1").count() == 1, f"{label}: H1 count"
        assert page.locator('a[aria-label="Invisible Revenue home"]').count() == 1
        assert "Find what the ledger" in page.locator("h1").inner_text()
        assert "component demo uses synthetic records" in page.get_by_role("status").inner_text().lower()

        layout = page.evaluate("""() => ({
          documentWidth: document.documentElement.scrollWidth,
          windowWidth: window.innerWidth,
          background: getComputedStyle(document.body).backgroundColor,
          lang: document.documentElement.lang,
          title: document.title,
          loadedFontFaces: Array.from(document.fonts).map(font => font.family),
          palette: ['--ivory','--beige','--ink','--burgundy','--olive'].map(
            key => getComputedStyle(document.documentElement).getPropertyValue(key).trim()
          )
        })""")
        assert layout["documentWidth"] <= layout["windowWidth"] + 1, f"{label}: horizontal overflow {layout}"
        assert layout["background"] == "rgb(245, 241, 232)", f"{label}: incorrect background {layout}"
        assert layout["lang"] == "en", f"{label}: missing html language"
        assert {'Newsreader', 'IBM Plex Sans'}.issubset(set(layout['loadedFontFaces'])), f"{label}: required editorial fonts missing: {layout['loadedFontFaces']}"
        assert layout["palette"] == ["#F5F1E8", "#E3DACB", "#252421", "#702F38", "#515A40"], layout
        assert not javascript_errors, f"{label}: page errors: {javascript_errors}"
        assert not console_errors, f"{label}: browser console errors: {console_errors}"

        path = SCREENSHOT_DIR / f"{label}-{width}x{height}.png"
        page.screenshot(path=str(path), full_page=True, animations="disabled")
        results.append({"viewport": label, "size": f"{width}x{height}", "screenshot": str(path), **layout})
        page.close()
    browser.close()

print("REAL_BROWSER_ACCEPTANCE=" + json.dumps(results, ensure_ascii=False))
