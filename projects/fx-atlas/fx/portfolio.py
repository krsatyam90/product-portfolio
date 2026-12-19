"""Read-only cross-book diagnostics from latest persisted scans."""
import json
import pandas as pd
from .data import PAIRS, now

def snapshot(agent,mode):
    with agent.db() as c:
        records=[]
        for pair in PAIRS:
            key=f'{mode}:{pair}'; row=c.execute('SELECT result FROM scans WHERE key=? ORDER BY id DESC LIMIT 1',(key,)).fetchone(); book=c.execute('SELECT state FROM books WHERE key=?',(key,)).fetchone()
            if row: records.append((json.loads(row[0]),json.loads(book[0]) if book else None))
    series={}; exposures=[]; gross=net=0.; usable=0
    for r,s in records:
        rows=r['passport']['evidence']['ohlc'] if 'passport' in r else r['prices']; d=pd.DataFrame(rows).set_index('time'); d.index=pd.to_datetime(d.index,utc=True); ret=d.close.pct_change().where(d.index.to_series().diff()==pd.Timedelta(hours=1)); series[r['pair']]=ret.tail(240)
        q=s['position'] if s else None; last=float(d.close.iloc[-1]); notional=q['side']*q['units']*last if q else 0.; gross+=abs(notional); net+=notional
        age=(pd.Timestamp(now())-(d.index[-1]+pd.Timedelta(hours=1))).total_seconds(); is_fresh=mode=='demo' or 0<=age<=5400; usable+=int(is_fresh)
        exposures.append(dict(pair=r['pair'],asof=r['asof'],fresh=is_fresh,notional=notional,position=bool(q),paper_checkpoint=s['last'] if s else None))
    aligned=pd.DataFrame(series).dropna(); corr=aligned.corr() if len(aligned)>=30 else pd.DataFrame(); matrix=[[float(v) if pd.notna(v) else None for v in row] for row in corr.to_numpy()]; stress=[dict(move_pct=i,pnl=net*i/100) for i in [-2,-1,1,2]]
    return dict(mode=mode,books=exposures,pairs=list(corr.columns),matrix=matrix,aligned_hours=len(aligned),gross_usd=gross,net_base_usd=net,usd_shock=stress,coverage=len(records),fresh_count=usable,note='Independent virtual books, latest saved scans only. Stress assumes all base currencies move together versus USD; not VaR, not a shared capital limit. Stale snapshots are not current exposures.')
