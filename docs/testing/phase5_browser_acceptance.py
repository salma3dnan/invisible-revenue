"""Exercise the synthetic reference in Chromium and capture actual browser screenshots."""

import json
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def luminance(rgb):
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4

    return sum(weight * linear(channel) for weight, channel in zip((.2126, .7152, .0722), rgb))


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + .05) / (low + .05)


directory = Path("docs/design/screenshots")
directory.mkdir(parents=True, exist_ok=True)
base = os.getenv("SHOWCASE_BASE_URL", "http://127.0.0.1:3000")
results = []
with sync_playwright() as playwright:
    executable = os.getenv("SHOWCASE_CHROMIUM")
    browser = playwright.chromium.launch(executable_path=executable)
    for width, height in ((1440, 900), (1280, 800), (768, 900), (390, 844)):
        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        assert page.goto(f"{base}/design-system", wait_until="load").status == 200
        page.evaluate("document.fonts.ready")
        expect(page.get_by_role("heading", name="Design system", exact=True)).to_be_visible()
        expect(page.get_by_text("Synthetic demonstration data")).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        for font, size in (("Newsreader", 48), ("IBM Plex Sans", 16), ("IBM Plex Mono", 14)):
            assert page.evaluate("font => document.fonts.check(font)", f'{size}px "{font}"')
        expect(page.get_by_role("table")).to_be_visible()
        if width == 390:
            amount = page.get_by_role("columnheader", name="Amount")
            assert amount.bounding_box()["x"] + amount.bounding_box()["width"] <= width
            expect(page.get_by_role("cell", name="MYR 24,680.00")).to_be_visible()
        page.keyboard.press("Tab")
        skip = page.get_by_role("link", name="Skip to content")
        expect(skip).to_be_focused()
        assert skip.evaluate("e => getComputedStyle(e).outlineStyle !== 'none'")
        page.keyboard.press("Enter")
        expect(page.get_by_role("main")).to_be_focused()
        search = page.get_by_role("searchbox", name="Search findings")
        search.fill("DEMO-019")
        expect(page.get_by_role("row")).to_have_count(2)
        row = page.get_by_role("button", name="Receipt awaiting allocation")
        row.focus()
        page.keyboard.press("Enter")
        drawer = page.get_by_role("dialog", name="Evidence preview")
        expect(drawer).to_be_visible()
        expect(drawer.get_by_text("Unallocated cash")).to_be_visible()
        expect(drawer.get_by_role("button", name="Close")).to_be_focused()
        page.keyboard.press("Tab")
        assert drawer.evaluate("e => e.contains(document.activeElement) || document.activeElement === document.body")
        page.keyboard.press("Escape")
        expect(drawer).not_to_be_visible()
        expect(row).to_be_focused()
        search.fill("no matching reference")
        expect(page.get_by_text("No matching findings")).to_be_visible()
        page.get_by_role("button", name="Clear filters").click()
        page.get_by_label("Classification", exact=True).select_option("recovered")
        expect(page.get_by_role("row")).to_have_count(2)
        page.get_by_role("button", name="Clear filters").click()
        page.get_by_role("button", name="Amount").click()
        expect(page.get_by_role("columnheader", name="Amount")).to_have_attribute("aria-sort", "ascending")
        page.get_by_text("Actions", exact=True).click()
        page.get_by_role("button", name="About this register").click()
        expect(page.get_by_role("dialog", name="About this register")).to_be_visible()
        page.keyboard.press("Escape")
        page.get_by_role("button", name="Validate reference").click()
        expect(page.get_by_role("textbox", name="Evidence reference")).to_have_attribute("aria-invalid", "true")
        expect(page.get_by_text("Enter an evidence reference.")).to_be_visible()

        css = page.evaluate("""() => {
          const style = getComputedStyle(document.documentElement);
          return Object.fromEntries(['ivory','ink','burgundy','olive','beige','stone','paper','surface']
            .map(key => [key, style.getPropertyValue('--' + key).trim().slice(1).match(/../g).map(x => parseInt(x, 16))]));
        }""")
        pairs = [("ink", "ivory"), ("stone", "ivory"), ("ink", "beige"), ("stone", "surface"),
                 ("burgundy", "surface"), ("olive", "surface"), ("paper", "burgundy")]
        sidebar_color = page.locator(".ds-brand-caption").evaluate("e => getComputedStyle(e).color")
        assert sidebar_color == f"rgb({', '.join(map(str, css['ink']))})"
        ratios = {f"{fg}/{bg}": round(contrast(css[fg], css[bg]), 2) for fg, bg in pairs}
        assert min(ratios.values()) >= 4.5, ratios
        assert not errors, errors
        screenshot = None
        if width in (1440, 390):
            page.reload(wait_until="load")
            page.evaluate("document.fonts.ready")
            screenshot = str(directory / f"phase5-showcase-{width}x{height}.png")
            page.screenshot(path=screenshot, full_page=True, animations="disabled")
        results.append({"viewport": width, "contrast": ratios, "screenshot": screenshot})
        page.close()
    browser.close()

print("DESIGN_SYSTEM_BROWSER=" + json.dumps(results))
