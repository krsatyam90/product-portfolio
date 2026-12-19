import os, sqlite3, json, secrets, hashlib, hmac
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
ROOT=Path(__file__).parent
DB=Path(os.getenv('AUTOPULSE_DB',str(ROOT/'workspace.db')))
DB.parent.mkdir(parents=True,exist_ok=True)
app=FastAPI(title='AutoPulse Product Operations',version='3.0')
@contextmanager
def db():
    c=sqlite3.connect(DB); c.row_factory=sqlite3.Row
    try:
        c.execute('PRAGMA foreign_keys=ON'); c.execute('PRAGMA busy_timeout=5000'); yield c; c.commit()
    finally: c.close()
def now(): return datetime.now(timezone.utc).isoformat()
def digest(s): return hashlib.sha256(s.encode()).hexdigest()
def init():
    with db() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, role TEXT, expires INTEGER); CREATE TABLE IF NOT EXISTS opportunities(id INTEGER PRIMARY KEY, title TEXT, evidence TEXT, source TEXT, reach INTEGER, impact REAL, confidence REAL, effort REAL, owner TEXT, metric TEXT, baseline REAL, target REAL, observed REAL, status TEXT DEFAULT 'Discovery'); CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY, opportunity INTEGER, action TEXT, role TEXT, at TEXT);''')
        if not c.execute('SELECT 1 FROM opportunities LIMIT 1').fetchone():
            d=json.loads((ROOT/'complaints.json').read_text())
            for x in d['clusters']:
                c.execute('INSERT INTO opportunities(title,evidence,source,reach,impact,confidence,effort,owner,metric,baseline,target) VALUES(?,?,?,?,?,?,?,?,?,?,?)',(' / '.join(x['terms'][:2]),json.dumps(x['examples']),d['source'],x['count'],2,.5,2,'Unassigned','Complaint rate per 1000 active vehicles',None,None))
init()
class Login(BaseModel):
    role: str
    password: str
@app.post('/api/login')
def login(body:Login):
    if body.role not in ('editor','viewer'): raise HTTPException(401,'Invalid credentials')
    password=os.getenv('AUTOPULSE_'+body.role.upper()+'_PASSWORD')
    if not password or not hmac.compare_digest(password,body.password): raise HTTPException(401,'Invalid credentials')
    token=secrets.token_urlsafe(32)
    with db() as c: c.execute("INSERT INTO sessions VALUES(?,?,strftime('%s','now')+28800)",(digest(token),body.role))
    return {'token':token,'role':body.role}
def auth(authorization:str=Header(default='')):
    with db() as c: row=c.execute("SELECT role FROM sessions WHERE token=? AND expires>strftime('%s','now')",(digest(authorization.removeprefix('Bearer ')),)).fetchone()
    if not row: raise HTTPException(401,'Sign in required')
    return row['role']
@app.get('/api/opportunities')
def opportunities(role=Depends(auth)):
    with db() as c: return [dict(r) | {'score':round(r['reach']*r['impact']*r['confidence']/r['effort'],2)} for r in c.execute('SELECT * FROM opportunities')]
class Opportunity(BaseModel):
    title:str=Field(min_length=1,max_length=200); evidence:str=Field(min_length=1,max_length=10000); source:str=Field(min_length=1,max_length=300); reach:int=Field(ge=0); impact:float=Field(ge=0,le=3); confidence:float=Field(ge=0,le=1); effort:float=Field(gt=0); owner:str; metric:str; baseline:float|None=None; target:float|None=None; observed:float|None=None; status:str='Discovery'
@app.post('/api/opportunities')
@app.put('/api/opportunities/{id}')
def save(body:Opportunity,id:int|None=None,role=Depends(auth)):
    if role!='editor': raise HTTPException(403,'Editor required')
    if body.status not in ('Discovery','Planned','In delivery','Measuring','Closed'): raise HTTPException(422,'Invalid status')
    if body.status in ('Measuring','Closed') and (body.baseline is None or body.target is None): raise HTTPException(422,'Baseline and target required')
    if body.status=='Closed' and body.observed is None: raise HTTPException(422,'Observed outcome required')
    values=body.model_dump(); keys=list(values)
    if any(isinstance(v,float) and not math.isfinite(v) for v in values.values()): raise HTTPException(422,'Numbers must be finite')
    with db() as c:
        if id is None: id=c.execute(f"INSERT INTO opportunities({','.join(keys)}) VALUES({','.join('?' for k in keys)})",list(values.values())).lastrowid
        else:
            if not c.execute(f"UPDATE opportunities SET {','.join(k+'=?' for k in keys)} WHERE id=?",[*values.values(),id]).rowcount: raise HTTPException(404,'Not found')
        c.execute('INSERT INTO audit(opportunity,action,role,at) VALUES(?,?,?,?)',(id,body.status,role,now()))
    return {'id':id}
@app.get('/api/audit')
def audit(role=Depends(auth)):
    with db() as c: return [dict(r) for r in c.execute('SELECT * FROM audit ORDER BY id DESC LIMIT 100')]
@app.get('/')
def home(): return FileResponse(ROOT/'web/index.html')
@app.get('/analytics')
def analytics(): return FileResponse(ROOT/'phase2.html')

# Phase 4–6: pilot workspace. The existing opportunity schema remains compatible.
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from typing import Literal
import math

app.title = 'AutoPulse | Product Intelligence'
app.version = '6.0'
with db() as c:
    c.executescript('''
    CREATE TABLE IF NOT EXISTS interviews (
      id INTEGER PRIMARY KEY, participant TEXT NOT NULL, persona TEXT NOT NULL,
      problem TEXT NOT NULL, workaround TEXT NOT NULL, severity INTEGER NOT NULL,
      minutes REAL, evidence TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS trials (
      id INTEGER PRIMARY KEY, participant TEXT NOT NULL, scenario TEXT NOT NULL,
      baseline_minutes REAL NOT NULL, product_minutes REAL NOT NULL,
      baseline_quality INTEGER NOT NULL, product_quality INTEGER NOT NULL,
      notes TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS feedback (
      id INTEGER PRIMARY KEY, participant TEXT NOT NULL, rating INTEGER NOT NULL,
      comment TEXT NOT NULL, created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS release_reviews (
      id INTEGER PRIMARY KEY, version TEXT NOT NULL, cohort TEXT NOT NULL,
      attempted INTEGER NOT NULL, successful INTEGER NOT NULL,
      blocker TEXT NOT NULL, decision TEXT NOT NULL, rationale TEXT NOT NULL,
      created_at TEXT NOT NULL);
    ''')

class Interview(BaseModel):
    participant: str = Field(min_length=1,max_length=80)
    persona: Literal['Product','Engineering / QA','Support','Other']
    problem: str = Field(min_length=1,max_length=3000)
    workaround: str = Field(min_length=1,max_length=3000)
    severity: int = Field(ge=1,le=5)
    minutes: float | None = Field(default=None,ge=0,le=10080)
    evidence: str = Field(min_length=1,max_length=2000)

class Trial(BaseModel):
    participant: str = Field(min_length=1,max_length=80)
    scenario: str = Field(min_length=1,max_length=300)
    baseline_minutes: float = Field(gt=0,le=10080)
    product_minutes: float = Field(gt=0,le=10080)
    baseline_quality: int = Field(ge=0,le=5)
    product_quality: int = Field(ge=0,le=5)
    notes: str = Field(max_length=3000)

class Feedback(BaseModel):
    participant: str = Field(min_length=1,max_length=80)
    rating: int = Field(ge=1,le=5)
    comment: str = Field(min_length=1,max_length=3000)

class ReleaseReview(BaseModel):
    version: str = Field(min_length=1,max_length=80)
    cohort: str = Field(min_length=1,max_length=100)
    attempted: int = Field(gt=0,le=10000000)
    successful: int = Field(ge=0,le=10000000)
    blocker: Literal['Yes','No','Unknown']
    decision: Literal['Hold','Investigate','Recommend review']
    rationale: str = Field(min_length=1,max_length=3000)

from statistics import median, mean

def insert_record(table, body, role):
    if role != 'editor': raise HTTPException(403,'Editor required')
    values=body.model_dump() | {'created_at':now()}
    if any(isinstance(v,float) and not math.isfinite(v) for v in values.values()):
        raise HTTPException(422,'Numbers must be finite')
    with db() as c:
        row=c.execute(f"INSERT INTO {table} ({','.join(values)}) VALUES ({','.join('?' for _ in values)})",list(values.values()))
        return {'id':row.lastrowid}

@app.get('/api/pilot')
def pilot(role=Depends(auth)):
    with db() as c:
        records={t:[dict(r) for r in c.execute(f'SELECT * FROM {t} ORDER BY id DESC')] for t in ('interviews','trials','feedback','release_reviews')}
    trials=records['trials']
    records['metrics']={
        'interviews':len(records['interviews']),
        'participants':len({r['participant'] for r in trials}),
        'median_time_saved_pct': round(median([100*(1-r['product_minutes']/r['baseline_minutes']) for r in trials]),1) if trials else None,
        'quality_noninferior_pct':round(100*sum(r['product_quality']>=r['baseline_quality'] for r in trials)/len(trials),1) if trials else None,
        'feedback_mean':round(mean([r['rating'] for r in records['feedback']]),2) if records['feedback'] else None,
    }
    return records

@app.post('/api/interviews',status_code=201)
def add_interview(body:Interview,role=Depends(auth)):
    return insert_record('interviews',body,role)

@app.post('/api/trials',status_code=201)
def add_trial(body:Trial,role=Depends(auth)):
    return insert_record('trials',body,role)

@app.post('/api/feedback',status_code=201)
def add_feedback(body:Feedback,role=Depends(auth)):
    return insert_record('feedback',body,role)

@app.post('/api/release-reviews',status_code=201)
def add_release_review(body:ReleaseReview,role=Depends(auth)):
    if body.successful>body.attempted: raise HTTPException(422,'Successful updates cannot exceed attempted updates')
    if body.decision=='Recommend review' and (body.blocker!='No' or body.successful/body.attempted<.995):
        raise HTTPException(422,'Review gate requires no known blockers and at least 99.5% success')
    return insert_record('release_reviews',body,role)

@app.get('/api/demo-data')
def demo_data(role=Depends(auth)):
    return {k:json.loads((ROOT/(k+'.json')).read_text()) for k in ('data','advanced','complaints')}

@app.post('/api/logout')
def logout(authorization:str=Header(default=''),role=Depends(auth)):
    with db() as c: c.execute('DELETE FROM sessions WHERE token=?',(digest(authorization.removeprefix('Bearer ')),))
    return {'ok':True}

@app.get('/healthz')
def health():
    with db() as c: c.execute('SELECT 1').fetchone()
    return {'status':'ok','version':'6.0'}

@app.middleware('http')
async def security_headers(request,call_next):
    response=await call_next(request)
    response.headers['X-Content-Type-Options']='nosniff'
    response.headers['X-Frame-Options']='DENY'
    response.headers['Referrer-Policy']='no-referrer'
    if request.url.path.startswith('/api/'): response.headers['Cache-Control']='no-store'
    return response

@app.get('/legacy')
def legacy(): return FileResponse(ROOT/'web/legacy.html')

app.mount('/assets', StaticFiles(directory=ROOT/'web/assets'), name='assets')


# Public reference data is isolated from paper execution and internal records.
from fastapi import Request as IncomingRequest
import json
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import Request, urlopen


def public_data(query):
    params = parse_qs(query)
    vehicle={k:params[k][0].strip() for k in ('make','model','modelYear')}
    if any(not v or len(v)>60 for v in vehicle.values()) or not vehicle['modelYear'].isdigit():
        raise ValueError('Invalid vehicle')
    url='https://api.nhtsa.gov/recalls/recallsByVehicle?'+urlencode(vehicle)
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
