"""Run against a demo-enabled server: python tests/browser_smoke.py."""
import os
from playwright.sync_api import expect, sync_playwright

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("ASAAN_CHROMIUM_PATH"), args=["--no-sandbox"])
    for width in (360, 390, 1280):
        page = browser.new_page(viewport={"width": width, "height": 900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto("http://localhost:8765", wait_until="domcontentloaded")
        page.get_by_role("button", name="Open hackathon demo").click(timeout=15000)
        expect(page.get_by_role("heading", name="Asaan Mechanic's", exact=True)).to_be_visible()
        page.get_by_role("button", name="Start a breakdown check").click()
        page.get_by_role("button", name="Show example: engine overheating").click()
        expect(page.get_by_text("Do not open a hot radiator cap", exact=False)).to_be_visible()
        page.get_by_role("button", name="Find a sample workshop").click()
        expect(page.get_by_role("heading", name="Sample workshop A")).to_be_visible()
        expect(page.get_by_role("heading", name="Sample workshop B")).to_have_count(0)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.get_by_role("button", name="Exit demo").click()
        expect(page.get_by_role("button", name="Open hackathon demo")).to_be_visible()
        assert not errors, errors
        print(f"Browser walkthrough passed at {width}px")
        page.close()
    browser.close()
