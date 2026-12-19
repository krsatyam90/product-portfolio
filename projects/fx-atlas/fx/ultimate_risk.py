"""Aggregate paper reservations and empirical portfolio risk, not capital guarantees."""
import json
import numpy as np
import pandas as pd
from .data import PAIRS

def reservations(c,mode,exclude,policy):
    gross=0.; signed=0.; details=[]
    for key,raw in c.execute('SELECT key,state FROM books WHERE key LIKE ?',(mode+':%',)):
        if key==exclude: continue
        s=json.loads(raw); q=s.get('position'); pending=s.get('pending')
        if q: amount=abs(q['units']*q['entry']); side=q['side']
        elif pending: amount=max(0,s['cash'])*policy.max_notional; side=pending['side']
        else: continue
        gross+=amount; signed+=amount*side; details.append(dict(key=key,reserved=amount,side=side))
    return gross,signed,details

def gate(c,mode,key,s,policy):
    gross,net,details=reservations(c,mode,key,policy)
    # Conservative reserve at per-book cap. Entry notionals, not continuously marked prices.
    reserve=max(0,s['cash'])*policy.max_notional
    limit=policy.capital # $10k across independent virtual books
    ok=gross+reserve<=limit
    return dict(ok=ok,other_gross=gross,other_net=net,candidate_reserve=reserve,gross_limit=limit,details=details,note='Entry-notional and pending reservations; does not force liquidation or cap gap losses.')

def tail_risk(agent,mode):
    series={}; exposures={}; stale=[]
    with agent.db() as c:
        for pair in PAIRS:
            key=f'{mode}:{pair}'; row=c.execute('SELECT result FROM scans WHERE key=? ORDER BY id DESC LIMIT 1',(key,)).fetchone(); book=c.execute('SELECT state FROM books WHERE key=?',(key,)).fetchone(); q=json.loads(book[0]).get('position') if book else None
            if not q: continue
            if not row: return dict(available=False,reason='Position missing market snapshot')
            r=json.loads(row[0]); d=pd.DataFrame(r['passport']['evidence']['ohlc']).set_index('time'); d.index=pd.to_datetime(d.index,utc=True)
            if mode=='connected' and (pd.Timestamp.now(tz='UTC')-d.index[-1]-pd.Timedelta(hours=1)).total_seconds()>5400: stale.append(pair)
            series[pair]=d.close.pct_change().where(d.index.to_series().diff()==pd.Timedelta(hours=1)); exposures[pair]=float(q['units']*q['side']*d.close.iloc[-1])
    if not exposures: return dict(available=False,reason='No open paper positions; risk not estimated.')
    if stale: return dict(available=False,reason='Stale snapshots: '+', '.join(stale))
    aligned=pd.DataFrame(series).dropna().tail(1000)
    return empirical(aligned,exposures)

def empirical(aligned,exposures):
    if len(aligned)<100: return dict(available=False,reason='Need 100 aligned contiguous hourly returns.')
    w=np.array([exposures[k] for k in aligned.columns]); pnl=aligned.to_numpy()@w; loss=-pnl; q=float(np.quantile(loss,.95)); es=float(loss[loss>=q].mean()); rng=np.random.default_rng(19)
    draws=rng.choice(pnl,size=(5000,24),replace=True).sum(axis=1); v=float(np.quantile(-draws,.95)); e=float((-draws)[-draws>=v].mean())
    return dict(available=True,hours=len(pnl),historical_var95=q,historical_cvar95=es,bootstrap_24h_var95=v,bootstrap_24h_cvar95=e,exposures=exposures,note='Linear P&L approximation, fixed exposures, IID bootstrap ignores serial dependence and gaps; not a loss ceiling.')
