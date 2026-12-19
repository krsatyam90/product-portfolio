"""Optional UI smoke test with Playwright, using an in-process FastAPI bridge."""
import tempfile, os
from pathlib import Path
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
import server
from fx.agent import Agent

def main():
    with tempfile.TemporaryDirectory() as td:
        server.agent=Agent(Path(td)/'smoke.sqlite'); client=TestClient(server.app)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox']); page=browser.new_page(viewport={'width':1440,'height':1050},device_scale_factor=1); errors=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            def api(path, method, body):
                res=client.request(method,path,content=body,headers={'content-type':'application/json'}); return {'status':res.status_code,'body':res.json()}
            page.expose_function('testApi',api)
            html=Path('web/index.html').read_text(); html=html.replace('<link rel="stylesheet" href="/style.css">','<style>'+Path('web/style.css').read_text()+'</style>').replace('<script src="/app.js"></script>','').replace('<script src="/ultimate.js"></script>','')
            page.set_content(html)
            page.evaluate("()=>{window.fetch=async(path,opts={})=>{const r=await window.testApi(path,opts.method||'GET',opts.body||null);return {ok:r.status>=200&&r.status<300,json:async()=>r.body}};}")
            page.add_script_tag(content=Path('web/app.js').read_text()); page.wait_for_function("document.querySelector('#status').textContent.includes('SYNTHETIC HISTORICAL DEMO')",timeout=60000)
            assert 'Adaptive challenger' in page.locator('#arena').inner_text(); assert 'SHA-256' in page.locator('#passport').inner_text(); page.locator('#portfolio').click(); page.wait_for_function("document.querySelector('#portfolioData').textContent.includes('Gross notional')"); page.locator('#history').click(); page.wait_for_function("document.querySelector('#historyData').textContent.includes('EUR/USD')"); page.add_script_tag(content=Path('web/ultimate.js').read_text()); page.locator('#benchmark').click(); page.wait_for_function("document.querySelector('#quantResult').textContent.includes('Constant prior')",timeout=60000); page.locator('#registry').click(); page.wait_for_function("document.querySelector('#registryResult').textContent.includes('unreviewed')"); page.locator('#ask').click(); page.wait_for_function("document.querySelector('#askResult').textContent.includes('Retrieved evidence')"); page.locator('#ticks').click(); page.wait_for_function("document.querySelector('#tickResult').textContent.includes('Retained observations')"); page.locator('#validation').click(); page.wait_for_function("document.querySelector('#validationResult').textContent.includes('Verified scans')"); assert not errors,errors
            page.evaluate('window.scrollTo(0,0)'); page.screenshot(path=str(Path(os.getenv('FX_SCREENSHOT_DIR','.'))/'FX_Atlas_Ultimate_Dashboard.png'),full_page=False); page.locator('#benchmark').scroll_into_view_if_needed(); page.screenshot(path=str(Path(os.getenv('FX_SCREENSHOT_DIR','.'))/'FX_Atlas_Ultimate_Research.png'),full_page=False); browser.close(); print('Browser smoke passed: initial scan, committee, arena, portfolio, history.')
if __name__=='__main__':main()
