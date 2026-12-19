from dataclasses import dataclass, asdict
import math

@dataclass(frozen=True)
class Policy:
    capital: float=10000
    risk_fraction: float=.0025
    max_notional: float=.5
    daily_loss: float=.01
    max_drawdown: float=.05
    spread_pips: float=1.5
    slippage_pips: float=.5
    stop_atr: float=2
    reward_risk: float=2
    max_hold: int=12

    @property
    def side_cost(self): return (.5*self.spread_pips+self.slippage_pips)*.0001

def initial(policy=Policy()):
    return dict(cash=policy.capital,peak=policy.capital,day=None,day_start=policy.capital,position=None,pending=None,last=None,trades=[],curve=[],halt=False,day_halt=False,paused=False)

def equity(s,mid,p):
    q=s['position']
    return s['cash'] if not q else s['cash']+q['side']*q['units']*(mid-q['side']*p.side_cost-q['entry'])

def close(s,mid,ts,reason,p):
    q=s['position']; fill=mid-q['side']*p.side_cost
    pnl=q['side']*q['units']*(fill-q['entry']); s['cash']+=pnl
    s['trades'].append({**q,'exit':fill,'exit_time':ts,'reason':reason,'pnl':pnl}); s['position']=None

def risk_gate(s,eq,p):
    s['peak']=max(s['peak'],eq)
    if eq<=s['day_start']*(1-p.daily_loss): s['day_halt']=True
    if eq<=s['peak']*(1-p.max_drawdown): s['halt']=True
    return not (s['halt'] or s['day_halt'] or s['paused'])

def step(s,ts,bar,p=Policy(),allow_entry=True,allow_gap=True):
    """Process one closed candle, with pending decision from a prior close only."""
    if s['last'] is not None and ts<=s['last']: raise ValueError('Non-increasing candle.')
    op,hi,lo,c=(float(bar[k]) for k in ('open','high','low','close'))
    if s['day']!=ts[:10]: s['day']=ts[:10]; s['day_start']=equity(s,op,p); s['day_halt']=False
    permitted=risk_gate(s,equity(s,op,p),p)
    q=s['pending']; s['pending']=None
    if not s['position'] and q and allow_entry and allow_gap and permitted:
        side=q['side']; dist=max(p.stop_atr*q['atr'],.0003); entry=op+side*p.side_cost
        budget=max(0,s['cash']*p.risk_fraction); units=math.floor(min(budget/(dist+2*p.side_cost),s['cash']*p.max_notional/entry))
        if units>0 and entry-side*dist>0 and entry+side*dist*p.reward_risk>0:
            s['position']=dict(side=side,units=units,entry=entry,stop=entry-side*dist,target=entry+side*dist*p.reward_risk,entry_time=ts,age=0)
    q=s['position']
    if q:
        side=q['side']; stop=q['stop']; target=q['target']; q['age']+=1
        # Conservative same-bar ambiguity: stop precedes target; adverse gaps use open.
        if (side==1 and op<=stop) or (side==-1 and op>=stop): close(s,op,ts,'gap_stop',p)
        elif (side==1 and lo<=stop) or (side==-1 and hi>=stop): close(s,stop,ts,'stop',p)
        elif (side==1 and hi>=target) or (side==-1 and lo<=target): close(s,target,ts,'target',p)
        elif q['age']>=p.max_hold: close(s,c,ts,'time',p)
    eq=equity(s,c,p)
    if not risk_gate(s,eq,p) and s['position'] and (s['halt'] or s['day_halt']): close(s,c,ts,'risk_halt',p); eq=s['cash']
    s['last']=ts; s['curve'].append({'time':ts,'equity':eq})

def queue(s,side,atr,allow=True):
    s['pending']=dict(side=int(side),atr=float(atr)) if side and allow and not (s['position'] or s['halt'] or s['day_halt'] or s['paused']) else None

def summary(s,p=Policy()):
    e=[p.capital]+[x['equity'] for x in s['curve']]; peak=e[0]; dd=0
    for v in e: peak=max(peak,v); dd=max(dd,1-v/peak)
    pnls=[t['pnl'] for t in s['trades']]; wins=sum(v>0 for v in pnls); losses=-sum(v for v in pnls if v<0)
    return dict(equity=e[-1],return_pct=100*(e[-1]/p.capital-1),max_drawdown_pct=100*dd,trade_count=len(pnls),win_rate=100*wins/len(pnls) if pnls else None,profit_factor=sum(v for v in pnls if v>0)/losses if losses else None,open_position=s['position'],halt=s['halt'],day_halt=s['day_halt'],paused=s['paused'])

def backtest(d,x,oos,p=Policy()):
    from .model import signal
    import pandas as pd
    s=initial(p); prior=None
    for ts,prob in oos.items():
        stamp=ts.isoformat(); step(s,stamp,d.loc[ts],p,allow_gap=prior is None or ts-prior==pd.Timedelta(hours=1)); queue(s,signal(x.loc[ts],prob),x.loc[ts].atr); prior=ts
    if s['position']:
        close(s,d.loc[prior,'close'],prior.isoformat(),'end_of_test',p); s['curve'][-1]['equity']=s['cash']
    return dict(summary=summary(s,p),curve=s['curve'],trades=s['trades'],policy=asdict(p))
