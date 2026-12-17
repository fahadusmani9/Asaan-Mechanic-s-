"""Local integration checks for the laptop layout and sample walkthrough."""
import os
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

base = "http://127.0.0.1:8765"
with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("ASAAN_CHROMIUM_PATH"), args=["--no-sandbox"])
    for width in (1024, 1366):
        tab = browser.new_page(viewport={"width": width, "height": 850})
        errors = []
        tab.on("pageerror", lambda exc: errors.append(str(exc)))
        tab.goto(base)
        expect(tab.get_by_role("heading", name="Asaan Mechanic's", exact=True)).to_be_visible(timeout=20000)
        expect(tab.get_by_role("button", name="Use photo or voice")).to_be_visible()
        expect(tab.get_by_role("button", name="Find nearby workshops")).to_be_visible()
        assert tab.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        cards = tab.locator('[class*="st-key-desktop_action_"]')
        boxes = [c.bounding_box() for c in cards.all()]
        assert len(boxes) == 3 and max(b["y"] for b in boxes)-min(b["y"] for b in boxes) < 4, boxes
        if width == 1366 and os.getenv("ASAAN_SCREENSHOT"):
            tab.screenshot(path=Path(os.environ["ASAAN_SCREENSHOT"]))
        tab.get_by_role("button", name="Start a breakdown check").click()
        tab.get_by_role("button", name="Show example: engine overheating").click()
        expect(tab.get_by_text("Do not open a hot radiator cap", exact=False)).to_be_visible()
        tab.get_by_role("button", name="Find a sample workshop").click()
        expect(tab.get_by_role("heading", name="Sample workshop A")).to_be_visible()
        assert not errors, errors
        tab.close()
        print(f"Desktop walkthrough passed at {width}px")
    browser.close()
