"""Forward paper evidence summary; does not certify profitability."""
import json
from .data import PAIRS
from .execution import summary
from .intelligence import digest

def report(agent,mode):
    with agent.db() as c:
        scans=[json.loads(r[0]) for r in c.execute('SELECT result FROM scans WHERE key LIKE ? ORDER BY id',(mode+':%',))]; books={k:json.loads(s) for k,s in c.execute('SELECT key,state FROM books WHERE key LIKE ?',(mode+':%',))}
    rows=[]
    for pair in PAIRS:
        rec=[s for s in scans if s['pair']==pair]; b=books.get(mode+':'+pair); times=sorted({s['asof'] for s in rec}); verified=sum(digest(s['passport']['evidence'])==s['passport']['id'] for s in rec)
        rows.append(dict(pair=pair,retained_scans=len(rec),unique_candles=len(times),first=times[0] if times else None,last=times[-1] if times else None,verified_passports=verified,blocked=sum(s['decision']=='BLOCKED' for s in rec),paper_advances=sum(bool(s['passport']['evidence']['advance']) for s in rec),book=summary(b,agent.policy) if b else None))
    return dict(mode=mode,rows=rows,note='Retained scan window (max 100 globally), not lifetime counts. Paper advances count requests, not fills. Paper ledger performance is simulated; no validated real-market edge or fills.')
