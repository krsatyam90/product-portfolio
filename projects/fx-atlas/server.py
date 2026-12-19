from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from fx.agent import Agent
from fx.data import FeedError, PAIRS

app=FastAPI(title='FX Atlas Ultimate / Local research agent')
agent=Agent(); ROOT=Path(__file__).parent
class Scan(BaseModel):
    pair: Literal['EUR/USD','GBP/USD','AUD/USD','NZD/USD']='EUR/USD'
    mode: Literal['demo','connected']='demo'
    advance: bool=False
class Pause(Scan):
    paused: bool=True
@app.get('/')
def index(): return FileResponse(ROOT/'web/index.html')
@app.get('/app.js')
def js(): return FileResponse(ROOT/'web/app.js',media_type='application/javascript')
@app.get('/style.css')
def css(): return FileResponse(ROOT/'web/style.css',media_type='text/css')
@app.get('/health')
def health(): return {'status':'ok','execution':'local paper only'}
@app.post('/api/scan')
def scan(body:Scan):
    try: return agent.scan(body.pair,body.mode,body.advance)
    except (FeedError, ValueError) as e: raise HTTPException(422,str(e)) from None
@app.post('/api/pause')
def pause(body:Pause): return agent.pause(body.pair,body.mode,body.paused)

from fx.data import latest_rate
from fx.portfolio import snapshot
from fx.intelligence import digest, VERSION
import json

@app.get('/api/rate')
def rate(pair:Literal['EUR/USD','GBP/USD','AUD/USD','NZD/USD']='EUR/USD'):
    try: return latest_rate(pair)
    except FeedError as e: raise HTTPException(422,str(e)) from None

@app.get('/api/portfolio')
def portfolio(mode:Literal['demo','connected']='demo'): return snapshot(agent,mode)

@app.get('/api/history')
def history(mode:Literal['demo','connected']='demo'):
    with agent.db() as c: rows=c.execute('SELECT result FROM scans WHERE key LIKE ? ORDER BY id DESC LIMIT 30',(mode+':%',)).fetchall()
    out=[]
    for (raw,) in rows:
        r=json.loads(raw); p=r.get('passport')
        if p: out.append(dict(id=p['id'],pair=r['pair'],asof=r['asof'],scanned=r['scanned'],decision=r['decision'],reasons=r['reasons']))
    return out

@app.get('/api/passport/{passport_id}')
def passport(passport_id:str):
    with agent.db() as c: rows=c.execute('SELECT result FROM scans ORDER BY id DESC LIMIT 100').fetchall()
    for (raw,) in rows:
        p=json.loads(raw).get('passport')
        if p and p['id']==passport_id: return dict(**p,hash_verified=digest(p['evidence'])==p['id'])
    raise HTTPException(404,'Passport not found in retained history.')

from fx import lab_registry as registry
from fx.ultimate_risk import tail_risk
from fx.global_data import macro_snapshot, cross_asset
from fx.evidence import answer, finbert
from fx.ticks import stats
import os
class Research(Scan):
    deep:bool=False
    boosters:bool=False
class Ask(Scan):
    question:str
    generate:bool=False
class Review(BaseModel):
    decision:Literal['reviewed','rejected','unreviewed']
def safe_call(fn,*args):
    try: return fn(*args)
    except (FeedError,ValueError) as e: raise HTTPException(422,str(e)) from None
@app.post('/api/ultimate/experiment')
def experiment(body:Research): return safe_call(registry.run,agent,body.pair,body.mode,body.deep,body.boosters)
@app.get('/api/ultimate/experiments')
def experiments(mode:Literal['demo','connected']='demo'): return registry.list_runs(agent,mode)
@app.post('/api/ultimate/review/{id}')
def review(id:str,body:Review): return safe_call(registry.review,agent,id,body.decision)
@app.get('/api/ultimate/replay/{id}')
def counterfactual(id:str): return safe_call(registry.replay_passport,agent,id)
@app.get('/api/ultimate/risk')
def risk(mode:Literal['demo','connected']='demo'): return tail_risk(agent,mode)
@app.get('/api/ultimate/macro')
def macro(): return safe_call(macro_snapshot)
@app.get('/api/ultimate/cross_asset')
def cross(): return safe_call(cross_asset)
@app.post('/api/ultimate/ask')
def ask(body:Ask):
    if not 1<=len(body.question.strip())<=1000: raise HTTPException(422,'Question must be 1–1000 characters.')
    return safe_call(answer,safe_call(registry.latest,agent,body.pair,body.mode),body.question,body.generate)
@app.post('/api/ultimate/finbert')
def sentiment(body:Scan): return safe_call(finbert,safe_call(registry.latest,agent,body.pair,body.mode))
@app.get('/api/ultimate/ticks')
def ticks(pair:Literal['EUR/USD','GBP/USD','AUD/USD','NZD/USD']='EUR/USD'):
    path=Path(os.getenv('FX_TICK_DB','runtime/ticks.sqlite')); path.parent.mkdir(parents=True,exist_ok=True); return stats(path,pair)
@app.get('/metrics')
def metrics():
    from fastapi.responses import PlainTextResponse
    with agent.db() as c:
        n=c.execute('SELECT COUNT(*) FROM scans').fetchone()[0]; b=c.execute('SELECT COUNT(*) FROM books').fetchone()[0]; registry.init(c); e=c.execute('SELECT COUNT(*) FROM experiments').fetchone()[0]
    return PlainTextResponse(f'# TYPE fx_retained_scans gauge\nfx_retained_scans {n}\n# TYPE fx_paper_books gauge\nfx_paper_books {b}\n# TYPE fx_experiments gauge\nfx_experiments {e}\n')
@app.get('/ultimate.js')
def ultimate_js(): return FileResponse(ROOT/'web/ultimate.js',media_type='application/javascript')
from fx.validation import report as validation_report
@app.get('/api/ultimate/validation')
def validation(mode:Literal['demo','connected']='demo'): return validation_report(agent,mode)


# Public reference data is isolated from paper execution and internal records.
from fastapi import Request as IncomingRequest
import json
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen


def public_data(query):
    params = parse_qs(query)
    from datetime import datetime,timezone,timedelta
    start=(datetime.now(timezone.utc).date()-timedelta(days=200)).isoformat()
    url = 'https://api.frankfurter.dev/v1/'+start+'..?base=USD&symbols=INR'
    req = Request(url, headers={'User-Agent': 'ProductPortfolio/1.0', 'Accept':'application/json'})
    with urlopen(req,timeout=9) as response:
        data = json.loads(response.read(2_000_000))
    return data


@app.get('/public-view')
def public_view():
    return FileResponse(ROOT/'web/public.html')


@app.get('/public-feed')
def public_feed(request: IncomingRequest):
    try:
        return public_data(request.url.query)
    except Exception:
        raise HTTPException(status_code=502, detail='Public provider unavailable') from None

@app.get('/public-news')
def central_bank_releases():
    """Official announcements only. Never enter the paper trading policy."""
    from xml.etree import ElementTree
    from email.utils import parsedate_to_datetime
    try:
        req = Request('https://www.federalreserve.gov/feeds/press_monetary.xml',
                      headers={'User-Agent':'ProductPortfolio/1.0'})
        with urlopen(req, timeout=12) as response:
            root = ElementTree.fromstring(response.read(1_000_000))
        items = []
        for row in root.findall('./channel/item'):
            link = row.findtext('link','').strip()
            if link.startswith('https://www.federalreserve.gov/') and row.findtext('title'):
                items.append(dict(title=row.findtext('title'),url=link,
                                  published=parsedate_to_datetime(row.findtext('pubDate')).isoformat()))
        if not items:
            raise ValueError()
        return items[:8]
    except Exception:
        raise HTTPException(status_code=502,detail='Federal Reserve feed unavailable') from None
