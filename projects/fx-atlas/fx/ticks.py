"""Read-only indicative tick collection; no broker execution."""
import json,math,os,time,sqlite3
from datetime import datetime,timezone
from .data import PAIRS,FeedError

def db(path):
    c=sqlite3.connect(path,timeout=20); c.execute('CREATE TABLE IF NOT EXISTS ticks(symbol TEXT, ts REAL, price REAL, bid REAL, ask REAL, PRIMARY KEY(symbol,ts,price,bid,ask))'); return c

def parse(msg,now=None):
    if msg.get('event')!='price' or msg.get('symbol') not in PAIRS: return None
    try:
        t=float(msg['timestamp']); p=float(msg['price']); now=time.time() if now is None else now
        if not math.isfinite(t) or not math.isfinite(p) or p<=0 or t<=0 or t>now+5: return None
        b,a=msg.get('bid'),msg.get('ask'); b=float(b) if b is not None else None; a=float(a) if a is not None else None
        if b is None or a is None or not(0<b<=a<math.inf): b=a=None
        return msg['symbol'],t,p,b,a
    except (ValueError,TypeError,KeyError): return None

def collect(path,seconds):
    import websocket
    from urllib.parse import quote
    key=os.getenv('TWELVE_DATA_API_KEY')
    if not key: raise FeedError('TWELVE_DATA_API_KEY required.')
    ws=None; end=time.monotonic()+seconds; heartbeat=0
    try:
        ws=websocket.create_connection('wss://ws.twelvedata.com/v1/quotes/price?apikey='+quote(key,safe=''),timeout=5)
        ws.send(json.dumps({'action':'subscribe','params':{'symbols':','.join(PAIRS)}}))
        while time.monotonic()<end:
            if time.monotonic()-heartbeat>10: ws.send(json.dumps({'action':'heartbeat'})); heartbeat=time.monotonic()
            try: msg=json.loads(ws.recv())
            except websocket.WebSocketTimeoutException: continue
            if msg.get('event')=='subscribe-status' and msg.get('status')=='error': raise FeedError('Stream subscription rejected.')
            row=parse(msg)
            if row:
                with db(path) as c: c.execute('INSERT OR IGNORE INTO ticks SELECT ?,?,?,?,? WHERE NOT EXISTS (SELECT 1 FROM ticks WHERE symbol=? AND ts=? AND price=? AND bid IS ? AND ask IS ?)',row+row)
    except (websocket.WebSocketException,OSError,ValueError): raise FeedError('Stream interrupted; check subscription and network.') from None
    finally:
        if ws: ws.close()

def stats(path,pair):
    import numpy as np
    with db(path) as c: rows=c.execute('SELECT ts,price,bid,ask FROM ticks WHERE symbol=? ORDER BY ts DESC LIMIT 1000',(pair,)).fetchall()
    rows=rows[::-1]; spreads=[(a-b)*10000 for _,_,b,a in rows if b is not None and a is not None]; ts=[r[0] for r in rows]
    return dict(pair=pair,count=len(rows),latest=datetime.fromtimestamp(ts[-1],timezone.utc).isoformat() if ts else None,age_seconds=max(0,time.time()-ts[-1]) if ts else None,median_spread_pips=float(np.median(spreads)) if spreads else None,spread_samples=len(spreads),median_tick_gap_seconds=float(np.median(np.diff(ts))) if len(ts)>1 else None,prices=[{'time':datetime.fromtimestamp(t,timezone.utc).isoformat(),'price':p,'bid':b,'ask':a} for t,p,b,a in rows[-100:]],note='Provider indicative observations only. Missing bid/ask stays missing; no order-book or executable fill claims.')
