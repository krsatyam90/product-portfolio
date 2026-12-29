"""Run with Python and Playwright from the repository root."""
from pathlib import Path
import os
import runpy
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
with sync_playwright() as api:
    browser = api.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH'))
    page = browser.new_page(viewport={'width':390,'height':850})
    page.set_default_timeout(4000)
    errors = []
    page.on('pageerror', lambda e:errors.append(str(e)))
    def open_demo(path):
        page.goto((ROOT/path).as_uri())
        assert not errors, errors
    open_demo('index.html')
    before=page.inner_text('#evalResult')
    page.fill('#evTarget','100')
    page.fill('#evRisk','0')
    page.locator('#evThreshold').fill('0.95')
    assert before and page.inner_text('#evalResult')!=before
    for query,expected in [('Queue Sense','fictional tickets'),('Forecast Bench','12 of 30')]:
        page.fill('#chatInput',query)
        page.press('#chatInput','Enter')
        assert expected in page.locator('#assistant').inner_text()
    for slug in ['queue-sense','forecast-bench','firsttask','careerbridge']:
        open_demo('projects/'+slug+'/index.html')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        if slug=='queue-sense':
            assert '6 auto-routed' in page.inner_text('#out')
            page.fill('#ticket','Something unfamiliar')
            assert 'Human review' in page.inner_text('#out')
            page.fill('#cut','100')
            assert '0 auto-routed' in page.inner_text('#out')
        elif slug=='forecast-bench':
            assert '12 of 30' in page.inner_text('#out')
            for w in range(20,81):
                page.fill('#window',str(w))
                assert 'NaN' not in page.inner_text('#bars')
        elif slug=='firsttask':
            page.click('#hint')
            page.fill('#answer',page.inner_text('#out'))
            page.click('#run')
            assert '✓' in page.inner_text('#out')
        else:
            assert 'SQL' in page.inner_text('#out')
            page.fill('#proof','')
            assert 'SQL →' in page.inner_text('#out')
    assert not errors, errors
    open_demo("projects/fifteen-or-fifty/index.html")
    assert "3 / 4" in page.inner_text("#result")
    page.fill("#cutoff", "3000")
    assert "4 / 4" in page.inner_text("#result")
    page.select_option("#rule", "none")
    assert "0 / 4" in page.inner_text("#result")
    assert page.is_disabled("#cutoff")
    assert not errors, errors
    browser.close()
    print('Portfolio checks passed')

runpy.run_path(str(ROOT / "projects" / "mixcheck" / "browser_test.py"))
