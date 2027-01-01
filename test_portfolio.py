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
    # Simulate Windows opening just index.html out of a compressed folder.
    from tempfile import TemporaryDirectory
    from shutil import copyfile
    single = TemporaryDirectory()
    entry = Path(single.name) / "index.html"
    copyfile(ROOT / "index.html", entry)
    page.context.set_offline(True)
    page.goto(entry.as_uri())
    assert page.locator('#top .chapters article:visible').count() == 1
    assert page.locator('#top').evaluate("e => getComputedStyle(e).position === 'relative'")
    assert page.locator('#top audio').evaluate_all("els => els.every(e => e.src.startsWith('data:audio/'))")
    assert page.locator('img').evaluate_all("els => els.every(e=>e.src.startsWith('data:image/'))")
    page.emulate_media(reduced_motion='reduce')
    page.reload()
    assert page.locator('#top audio').count() == 4
    assert page.locator('#top audio').evaluate_all('els => els.every(e=>e.paused)')
    assert page.locator('#cast').evaluate('img=>img.naturalWidth===1920')
    assert page.locator('.identity img').evaluate('img=>img.naturalWidth===1157')
    for width in (360, 768, 1440):
        page.set_viewport_size({'width':width,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert page.locator('.chapters .current').evaluate('el => el.getBoundingClientRect().right <= innerWidth && el.getBoundingClientRect().left >= 0')
        assert page.locator('#host').is_visible()
    page.click('#sound')
    page.wait_for_function('document.querySelector("#top audio").currentTime > .1')
    for i in range(4):
        page.wait_for_function('(i)=>!document.querySelectorAll("#top audio")[i].paused',arg=i)
        assert page.locator('#top audio').evaluate_all('els=>els.filter(e=>!e.paused).length===1')
        page.locator('#top audio').nth(i).evaluate('e=>e.currentTime=e.duration-.15')
    page.get_by_role("button", name="Replay presentation").wait_for()
    page.emulate_media(reduced_motion='no-preference')
    page.set_viewport_size({'width':390,'height':850})
    isolated = browser.new_page(viewport={'width':390,'height':850})
    isolated.add_init_script("HTMLMediaElement.prototype.play=()=>Promise.reject(new DOMException('Blocked','NotAllowedError'))")
    isolated.context.set_offline(True)
    isolated.goto(entry.as_uri())
    isolated.get_by_text('Unmute', exact=True).wait_for(timeout=4000)
    isolated.wait_for_function('document.querySelector("#host").getBoundingClientRect().x < innerWidth',timeout=4000)
    isolated.wait_for_function('document.querySelector("#top").dataset.scene === "1"',timeout=35000)
    isolated.close()
    page.context.set_offline(False)
    assert not errors, errors
    open_demo('index.html')
    single.cleanup()
    assert not errors, errors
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
    open_demo('projects/evalops/index.html')
    assert "Hold" in page.inner_text("#report")
    page.fill("#data", "[]")
    page.click("button[type=submit]")
    assert page.is_disabled("#save")
    assert page.inner_text("#error")
    page.click("#restoreSample")
    assert "Hold" in page.inner_text("#report")
    for project in ["careerbridge","cell-watch","claim-check","dispute-desk","firsttask","recall-check","return-lens","site-signal","voice-map"]:
        open_demo(f'projects/{project}/review.html')
        assert page.is_enabled('#save')
        expected = page.inner_text('#result')
        assert expected.startswith(('[', '{'))
        page.fill('#rows','[]')
        page.click('button:text("Run review")')
        assert page.is_disabled('#save')
        page.click('#restoreSample')
        assert page.inner_text('#result') == expected
        with page.expect_download() as download:
            page.click('#save')
        assert download.value.path().read_text(encoding="utf-8") == expected
    assert not errors, errors
    browser.close()
    print('Portfolio checks passed')

runpy.run_path(str(ROOT / "projects" / "mixcheck" / "browser_test.py"))
