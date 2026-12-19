import os, json, sqlite3
from pathlib import Path
from dataclasses import asdict
from threading import RLock
import pandas as pd
from .data import market, news, news_context, fresh, FeedError, now
from .model import research
from .intelligence import research_lab, committee, digest, VERSION
from .macro import events
from .ultimate_risk import gate
from .execution import Policy, initial, step, queue, summary, backtest

class Agent:
    def __init__(self, path=None):
        self.path=Path(path or os.getenv('FX_DB','runtime/agent.sqlite')); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.lock=RLock(); self.policy=Policy()
        with self.db() as c:
            c.execute('CREATE TABLE IF NOT EXISTS books (key TEXT PRIMARY KEY, state TEXT NOT NULL)')
            c.execute('CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY, key TEXT, created TEXT, result TEXT)')
        self.news_cache=None
    def db(self): return sqlite3.connect(self.path,timeout=30)
    def context(self,pair,mode):
        if mode=='demo': return dict(available=False,recent_count=0,pair_sentiment=None,flags=[],articles=[],note='Offline demo; news gate bypassed only for synthetic simulation.',calendar=dict(available=False,events=[],flags=[],source='Offline demo'))
        try:
            if not self.news_cache or (now()-self.news_cache[0]).total_seconds()>900:
                self.news_cache=(now(),news())
            c=news_context(self.news_cache[1],pair); c['note']='Headline filter and currency-specific provider sentiment.'
        except FeedError as exc:
            c=dict(available=False,recent_count=0,pair_sentiment=None,flags=[],articles=[],note=str(exc))
        try:
            cal=events(pair); c['calendar']=cal; c['flags']+=cal['flags']
        except FeedError as exc: c['calendar']=dict(available=False,events=[],flags=[],source=str(exc))
        return c
    def scan(self,pair,mode='demo',advance=False):
        with self.lock:
            d=market(pair,mode); x,oos,m=research(d); ctx=self.context(pair,mode); good=mode=='demo' or fresh(d)
            lab=research_lab(d,x,oos,self.policy); panel=committee(x,m,ctx,lab)
            reasons=list(panel['reasons'])
            if mode=='connected' and not ctx.get('calendar',{}).get('available'): reasons.append('Economic calendar unavailable or coverage unverified.')
            if not good: reasons.append('Closed candle feed is stale.')
            if mode=='connected' and not ctx['available']: reasons.append('Recent news is unavailable.')
            if ctx['flags']: reasons.append('Headline/calendar risk window.')
            # No conversion or leverage: independent hypothetical USD books for each pair.
            key=f'{mode}:{pair}'; stamp=d.index[-1].isoformat()
            with self.db() as c:
                c.execute('BEGIN IMMEDIATE'); row=c.execute('SELECT state FROM books WHERE key=?',(key,)).fetchone(); s=json.loads(row[0]) if row else initial(self.policy)
                before=json.loads(json.dumps(s)); aggregate=gate(c,mode,key,s,self.policy)
                if not aggregate['ok']: reasons.append('Aggregate paper reservation limit reached.')
                data_reasons=list(reasons)
                if s['halt'] or s['paused'] or s['day_halt']: reasons.append('Paper risk limit or manual pause active.')
                notes=[]
                if advance and good:
                    if s['last'] is None:
                        step(s,stamp,d.iloc[-1],self.policy,allow_entry=False); notes.append('Initialized at latest completed bar; no retrospective entries.')
                        queue(s,m['signal'],m['atr'],not reasons)
                    elif stamp>s['last']:
                        prior=pd.Timestamp(s['last']); newer=d[d.index>prior]
                        if prior not in d.index:
                            raise FeedError('Paper book checkpoint absent from provider history; state unchanged. Review manually.')
                        if len(newer)>1: s['pending']=None; notes.append('Missed multiple bars: pending entry canceled; existing position replayed.')
                        for ts,bar in newer.iterrows():
                            step(s,ts.isoformat(),bar,self.policy,allow_entry=(len(newer)==1 and not s['paused'] and not data_reasons),allow_gap=ts-prior==pd.Timedelta(hours=1)); prior=ts
                        queue(s,m['signal'],m['atr'],not data_reasons and gate(c,mode,key,s,self.policy)['ok'])
                    else:
                        if data_reasons and s['pending']:
                            s['pending']=None; notes.append('Pending entry canceled by current risk gates.')
                        notes.append('Already processed this candle; no duplicate execution.')
                    c.execute('INSERT OR REPLACE INTO books VALUES (?,?)',(key,json.dumps(s,allow_nan=False)))
                elif advance: notes.append('Stale data; paper book left unchanged.')
                reasons=list(data_reasons)
                if s['halt'] or s['paused'] or s['day_halt']: reasons.append('Paper risk limit or manual pause active.')
                result=dict(pair=pair,mode=mode,asof=stamp,scanned=now().isoformat(),fresh=good,source='Synthetic historical demo' if mode=='demo' else 'Twelve Data hourly closed OHLC (provider entitlement/delay applies)',model=m,news=ctx,decision='BLOCKED' if reasons else {1:'LONG hypothesis',-1:'SHORT hypothesis',0:'WAIT'}[m['signal']],reasons=reasons,notes=notes,backtest=backtest(d,x,oos,self.policy),paper=dict(summary=summary(s,self.policy),pending=s['pending'],last=s['last'],trades=s['trades'][-100:],curve=s['curve'][-500:]),prices=[dict(time=t.isoformat(),**{k:float(v) for k,v in r.items()}) for t,r in d.tail(160).iterrows()],policy=asdict(self.policy))
                result['aggregate_risk']=aggregate; result['lab']=lab; result['committee']=panel; result['calendar']=ctx.get('calendar',{})
                snapshot=[dict(time=t.isoformat(),**{k:float(v) for k,v in r.items()}) for t,r in d.iterrows()]
                import sklearn
                evidence=dict(version=VERSION,sklearn=sklearn.__version__,pair=pair,mode=mode,asof=stamp,scanned=result['scanned'],ohlc=snapshot,model=m,news=ctx,policy=result['policy'],committee=panel,decision=result['decision'],reasons=reasons,paper_before=before,paper_after=s,aggregate_risk=aggregate,advance=advance,notes=notes)
                result['passport']=dict(id=digest(evidence),evidence=evidence)
                c.execute('INSERT INTO scans(key,created,result) VALUES(?,?,?)',(key,result['scanned'],json.dumps(result,allow_nan=False)))
                c.execute('DELETE FROM scans WHERE id NOT IN (SELECT id FROM scans ORDER BY id DESC LIMIT 100)')
            return result
    def pause(self,pair,mode,paused):
        with self.lock,self.db() as c:
            c.execute('BEGIN IMMEDIATE'); key=f'{mode}:{pair}'; row=c.execute('SELECT state FROM books WHERE key=?',(key,)).fetchone(); s=json.loads(row[0]) if row else initial(self.policy)
            s['paused']=paused; s['pending']=None
            c.execute('INSERT OR REPLACE INTO books VALUES (?,?)',(key,json.dumps(s,allow_nan=False)))
        return {'paused':paused}
