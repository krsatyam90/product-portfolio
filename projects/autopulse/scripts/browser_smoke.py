import os, sys, tempfile
from pathlib import Path
from urllib.parse import urlsplit
os.chdir(Path(__file__).resolve().parents[1])
sys.path.insert(0,str(Path.cwd()))
_tmp=tempfile.TemporaryDirectory()
os.environ['AUTOPULSE_DB']=str(Path(_tmp.name)/'browser.db')
os.environ['AUTOPULSE_EDITOR_PASSWORD']='editor-test-only'
os.environ['AUTOPULSE_VIEWER_PASSWORD']='viewer-test-only'
from fastapi.testclient import TestClient
from server import app
client=TestClient(app)
def local_api(path, options):
    response=client.request(options.get('method','GET'),path,headers=options.get('headers',{}),content=options.get('body'))
    return {'ok':response.is_success,'data':response.json()}
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000}); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.expose_function('localAPI',local_api);page.set_content(Path('web/index.html').read_text().replace('<link rel="stylesheet" href="/assets/style.css">','').replace('<script defer src="/assets/app.js"></script>',''));page.add_style_tag(content=Path('web/assets/style.css').read_text());page.add_script_tag(content="window.fetch=async (path,opts)=>{const r=await window.localAPI(path,opts);return {ok:r.ok,json:async()=>r.data}};");page.add_script_tag(content=Path('web/assets/app.js').read_text());page.locator('[name=password]').fill('editor-test-only');page.get_by_role('button',name='Sign in').click();page.locator('#workspace').wait_for(state='visible');page.locator('#segment').select_option('EV scooter');page.screenshot(path='browser-smoke.png',full_page=True)
    page.locator('[data-page=vehicle]').click();page.locator('#vehicle-id').select_option(index=1);page.locator('#anomaly-id').select_option(index=1)
    page.locator('[data-page=roadmap]').click();page.locator('[data-ticket]').first.click();page.locator('[name=owner]').fill('QA test');page.get_by_role('button',name='Save opportunity').click();page.get_by_text('Saved to workspace.').wait_for()
    page.locator('[data-page=release]').click();page.locator('[name=rationale]').fill('Browser test only');page.get_by_role('button',name='Record review').click();page.get_by_text('Saved to workspace.').wait_for();page.locator('#cost').fill('2000')
    page.locator('[data-page=research]').click();page.locator('[name=participant]').fill('Test01');page.locator('[name=problem]').fill('Test problem');page.locator('[name=workaround]').fill('Test workaround');page.locator('[name=evidence]').fill('Test evidence');page.get_by_role('button',name='Record interview').click();page.get_by_text('Saved to workspace.').wait_for()
    page.locator('[data-page=pilot]').click();f=page.locator('#trial-form');f.locator('[name=participant]').fill('Test01');f.locator('[name=scenario]').fill('Case A');f.locator('[name=baseline_minutes]').fill('20');f.locator('[name=product_minutes]').fill('10');f.locator('[name=baseline_quality]').fill('4');f.locator('[name=product_quality]').fill('4');page.get_by_role('button',name='Record trial').click();page.get_by_text('Saved to workspace.').wait_for();page.get_by_text('50%',exact=True).first.wait_for(timeout=5000)
    f=page.locator('#feedback-form');f.locator('[name=participant]').fill('Test01');f.locator('[name=comment]').fill('test feedback');page.get_by_role('button',name='Record feedback').click();page.get_by_text('Saved to workspace.').wait_for()
    page.locator('[data-page=strategy]').click();page.locator('#team').fill('10');assert '₹86,667' in page.locator('#economics').inner_text()
    page.locator('#logout').click();page.locator('#signin').wait_for();page.locator('[name=role]').select_option('viewer');page.locator('[name=password]').fill('viewer-test-only');page.get_by_role('button',name='Sign in').click();page.locator('#workspace').wait_for(state='visible');page.locator('[data-page=roadmap]').click();assert page.get_by_role('button',name='Save opportunity').count()==0
    page.set_viewport_size({'width':390,'height':844});page.locator('[data-page=overview]').click();assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    assert not errors,errors
    print('Browser checks passed: login, filters, vehicle selection, roadmap write, release review, research, paired trial, feedback, economics, viewer role and mobile overview.')
    browser.close()
