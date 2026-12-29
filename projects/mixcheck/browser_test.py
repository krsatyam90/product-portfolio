"""Run with Python, Playwright and Chromium installed."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    for width in (360, 1280):
        page = browser.new_page(viewport={"width": width, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: errors.append(r.url) if r.url.startswith("http") else None)
        page.goto(Path(__file__).with_name("index.html").resolve().as_uri())
        assert page.inner_text("#delta") == "+20 pp"
        assert page.inner_text("#within") == "−5 pp"
        assert page.inner_text("#mix") == "+25 pp"
        assert page.evaluate("document.body.scrollWidth <= innerWidth")
        page.click("#edit")
        page.fill("#counts", "bad header")
        page.click("#run")
        assert "header" in page.inner_text("#error")
        page.click("#cancel")
        assert page.inner_text("#delta") == "+20 pp"
        page.click("#edit")
        csv = page.input_value("#counts").splitlines()[0] + "\nOrganic,20,4,40,20"
        page.set_input_files("#file", {"name":"data.csv","mimeType":"text/csv","buffer":csv.encode()})
        expect(page.locator("#counts")).to_have_value(csv)
        page.click("#run")
        assert page.inner_text("#within") == "+30 pp"
        assert page.inner_text("#mix") == "0 pp"
        with page.expect_download() as download:
            page.click("#save")
        assert csv in download.value.path().read_text(encoding="utf-8")
        page.click("#edit")
        page.click("#example")
        page.fill("#counts", page.input_value("#counts").replace("300,75", "300,90"))
        page.click("#run")
        assert page.inner_text("#within") == "−1 pp"
        page.reload()
        assert page.inner_text("#delta") == "+20 pp"
        assert not errors, errors
        page.close()
        print(width, "passed")
    browser.close()
