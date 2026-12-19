"""Persistent, manually reviewed experiments; never deploy candidates automatically."""
import json,platform
import pandas as pd
import sklearn
from .data import now,demo,validate,FeedError
from .quant import benchmark
from .intelligence import digest

def latest(agent,pair,mode):
    with agent.db() as c: row=c.execute('SELECT result FROM scans WHERE key=? ORDER BY id DESC LIMIT 1',(f'{mode}:{pair}',)).fetchone()
    if not row: raise FeedError('Analyze the selected pair and feed first.')
    return json.loads(row[0])

def init(c):
    c.execute("CREATE TABLE IF NOT EXISTS experiments (id TEXT PRIMARY KEY, created TEXT, pair TEXT, mode TEXT, report TEXT, review TEXT DEFAULT 'unreviewed')")

def run(agent,pair,mode,deep=False,boosters=False):
    d=demo(pair) if mode=='demo' else validate(pd.DataFrame(latest(agent,pair,mode)['passport']['evidence']['ohlc']).set_index('time'))
    report=benchmark(d,deep,boosters); report.update(pair=pair,mode=mode,created=now().isoformat(),python=platform.python_version(),sklearn=sklearn.__version__,deep=deep,boosters=boosters); rid=digest(report)
    with agent.db() as c: init(c); c.execute('INSERT INTO experiments (id,created,pair,mode,report) VALUES(?,?,?,?,?)',(rid,report['created'],pair,mode,json.dumps(report,allow_nan=False)))
    return dict(id=rid,**report,review='unreviewed')

def list_runs(agent,mode):
    with agent.db() as c: init(c); rows=c.execute('SELECT id,created,pair,report,review FROM experiments WHERE mode=? ORDER BY created DESC LIMIT 20',(mode,)).fetchall()
    return [dict(id=i,created=t,pair=p,models=json.loads(r)['models'],review=s) for i,t,p,r,s in rows]

def review(agent,id,decision):
    with agent.db() as c:
        init(c); n=c.execute('UPDATE experiments SET review=? WHERE id=?',(decision,id)).rowcount
    if not n: raise FeedError('Experiment not found.')
    return dict(id=id,review=decision,note='Review label only; active policy unchanged.')

def replay_passport(agent,id):
    with agent.db() as c: rows=[json.loads(r[0]) for r in c.execute('SELECT result FROM scans ORDER BY id DESC LIMIT 100')]
    for r in rows:
        p=r.get('passport',{})
        if p.get('id')!=id: continue
        if digest(p['evidence'])!=id: raise FeedError('Passport integrity check failed.')
        e=p['evidence']; ts=pd.Timestamp(e['asof']); future=[b for z in rows if z['pair']==e['pair'] and z['mode']==e['mode'] for b in z['passport']['evidence']['ohlc']]
        d=pd.DataFrame(future).drop_duplicates('time').set_index('time'); d.index=pd.to_datetime(d.index,utc=True); d=d.sort_index(); after=d[d.index>ts].head(12)
        if after.empty or after.index[0]-ts!=pd.Timedelta(hours=1): return dict(id=id,available=False,reason='No contiguous later candle retained. Collect forward scans.')
        from .execution import Policy,initial,queue,step,close
        policy=Policy(**e['policy']); out=[]
        for side in (0,1,-1):
            s=initial(policy); queue(s,side,e['model']['atr']); prev=ts
            for t,b in after.iterrows():
                if t-prev!=pd.Timedelta(hours=1): break
                step(s,t.isoformat(),b,policy); prev=t
            if s['position']: close(s,d.loc[prev,'close'],prev.isoformat(),'replay end',policy)
            out.append(dict(side=side,pnl=s['cash']-policy.capital,through=prev.isoformat()))
        return dict(id=id,available=True,alternatives=out,note='Isolated counterfactual virtual books; fixed costs, no historical news veto. Not actual fills.')
    raise FeedError('Passport not retained.')
