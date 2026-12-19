"""Causal regime and challenger research. No automatic model promotion."""
from dataclasses import replace
import hashlib, json
import numpy as np
import pandas as pd
from .execution import initial, step, queue, close, summary
from .model import signal, FEATURES

VERSION='3.0.0'
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def regimes(x):
    q=x.vol.shift(1).rolling(120,min_periods=48).quantile(.85)
    return pd.Series(np.select([q.isna(),x.vol>q,abs(x.trend)>x.atr_pct],['unknown','high volatility','trend'],default='range'),index=x.index)

def adaptive(row,p,regime):
    if regime=='trend': return signal(row,p)
    if regime=='range':
        if row.rsi<.30 and p>=.55: return 1
        if row.rsi>.70 and p<=.45: return -1
    return 0

def direction(row,p,regime,name):
    if name=='Adaptive challenger': return adaptive(row,p,regime)
    if name=='Fixed ML baseline': return signal(row,p)
    if name=='Trend baseline': return int(np.sign(row.trend)) if abs(row.trend)>row.atr_pct else 0
    if name=='Range baseline': return 1 if row.rsi<.30 else -1 if row.rsi>.70 else 0
    return 0

def replay(d,x,oos,rg,p,name):
    s=initial(p); prior=None
    for ts,prob in oos.items():
        step(s,ts.isoformat(),d.loc[ts],p,allow_gap=prior is None or ts-prior==pd.Timedelta(hours=1))
        queue(s,direction(x.loc[ts],prob,rg.loc[ts],name),x.loc[ts].atr); prior=ts
    if s['position']:
        close(s,d.loc[prior,'close'],prior.isoformat(),'end_of_test',p); s['curve'][-1]['equity']=s['cash']
    a=summary(s,p); pnl=[t['pnl'] for t in s['trades']]; a['expectancy']=float(np.mean(pnl)) if pnl else None
    a['curve']=s['curve']; return a

def research_lab(d,x,oos,p):
    rg=regimes(x); names=['Fixed ML baseline','Adaptive challenger','Trend baseline','Range baseline','No trade']; arena=[]
    for name in names:
        base=replay(d,x,oos,rg,p,name); stress=replay(d,x,oos,rg,replace(p,spread_pips=p.spread_pips*2,slippage_pips=p.slippage_pips*2),name)
        arena.append(dict(name=name,**base,stress_return_pct=stress['return_pct']))
    # Estimate next-observed-bar return quantiles from trailing realized contiguous hourly returns.
    ret=d.close.pct_change().where(d.index.to_series().diff()==pd.Timedelta(hours=1)); lo=ret.rolling(160,min_periods=80).quantile(.1); hi=ret.rolling(160,min_periods=80).quantile(.9)
    nxt=ret.shift(-1); ix=pd.Index(list(oos)); test=pd.concat([lo.rename('lo'),hi.rename('hi'),nxt.rename('next')],axis=1).reindex(ix).dropna(); coverage=float(((test['next']>=test.lo)&(test['next']<=test.hi)).mean()) if len(test) else None
    # Compare recent feature distributions with an earlier reference, using frozen reference deciles.
    drift=[]; ref=x.iloc[:-100]; recent=x.tail(100)
    for f in FEATURES:
        edges=np.unique(np.quantile(ref[f],np.linspace(0,1,11)))
        if len(edges)<2: continue
        edges[0]=-np.inf; edges[-1]=np.inf
        a=np.histogram(ref[f],edges)[0]+.5; b=np.histogram(recent[f],edges)[0]+.5; a=a/a.sum(); b=b/b.sum(); psi=float(np.sum((b-a)*np.log(b/a))); drift.append({'feature':f,'psi':psi})
    bins=[]; by_regime=[]; y=x.target
    for a,b in zip(np.linspace(0,1,6)[:-1],np.linspace(0,1,6)[1:]):
        pts=[(float(v),float(y.loc[t])) for t,v in oos.items() if a<=v<(b if b<1 else 1.00001)]
        if pts: bins.append(dict(n=len(pts),predicted=float(np.mean([v[0] for v in pts])),observed=float(np.mean([v[1] for v in pts]))))
    for name in ['trend','range','high volatility','unknown']:
        pts=[(v,y.loc[t]) for t,v in oos.items() if rg.loc[t]==name]
        if pts: by_regime.append(dict(regime=name,n=len(pts),brier=float(np.mean([(v-z)**2 for v,z in pts]))))
    price=float(d.close.iloc[-1]); low=float(lo.iloc[-1]); high=float(hi.iloc[-1]); hour=d.index[-1].hour
    return dict(regime=str(rg.iloc[-1]),session='UTC '+str(hour).zfill(2)+':00 bar; session proxy (no DST adjustment)',arena=arena,calibration=bins,regime_metrics=by_regime,drift=sorted(drift,key=lambda x:-x['psi']),forecast=dict(low=price*(1+low) if np.isfinite(low) else None,high=price*(1+high) if np.isfinite(high) else None,coverage=coverage,n=len(test),nominal=.8),note='Fixed strategies; no automatic promotion. OOS price-only replay, no historical news or calendar. Range is empirical, not a guaranteed prediction interval.')

def committee(x,m,ctx,lab):
    row=x.iloc[-1]; p=m['probability_up']; trend=int(np.sign(row.trend)); quant=1 if p>=.57 else -1 if p<=.43 else 0
    sent=ctx.get('pair_sentiment'); alt=m.get('challenger_probability'); alt_side=1 if alt is not None and alt>=.57 else -1 if alt is not None and alt<=.43 else 0
    votes=[dict(agent='Technical',view=trend,reason='EMA trend sign'),dict(agent='Quantitative',view=quant,reason=f'Logistic P(up)={p:.3f}'),dict(agent='Challenger',view=alt_side,reason='Gradient boosting probability; diagnostic only'),dict(agent='Regime',view=adaptive(row,p,lab['regime']),reason=lab['regime']),dict(agent='News',view=None if sent is None else int(np.sign(sent)),reason='Provider sentiment; context only'),dict(agent='Macro risk',view=0 if ctx.get('flags') else None,reason='Event flags; veto evaluated separately')]
    # Preserve baseline and abstain under high volatility or opposing challenger. No arbitrary score aggregation.
    side=m['signal']; reasons=[]
    if lab['regime'] in ('high volatility','unknown'): reasons.append('Regime governor: high volatility or insufficient regime history.')
    if side and alt_side==-side: reasons.append('Model disagreement: challenger strongly opposes baseline.')
    return dict(votes=votes,hypothesis=side,reasons=reasons,eligible=not reasons and bool(side))
