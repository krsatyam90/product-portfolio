import os
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import requests

PAIRS = {'EUR/USD': 1.08, 'GBP/USD': 1.27, 'AUD/USD': .66, 'NZD/USD': .61}
COLS = ['open','high','low','close']

class FeedError(RuntimeError):
    pass

def now():
    return datetime.now(timezone.utc)

def validate(df):
    df = df.copy()
    df.index = pd.to_datetime(df.index, utc=True)
    df = df[COLS].astype(float).sort_index()
    if df.index.has_duplicates or len(df) < 320 or not np.isfinite(df.to_numpy()).all():
        raise FeedError('Need at least 320 unique, finite OHLC bars.')
    if (df <= 0).any().any() or (df.high < df[['open','close','low']].max(axis=1)).any() or (df.low > df[['open','close','high']].min(axis=1)).any():
        raise FeedError('Invalid OHLC ranges.')
    if any(t.minute or t.second or t.microsecond for t in df.index):
        raise FeedError('Expected hourly UTC bar opening timestamps.')
    return df

def demo(pair, count=1100):
    # Deterministic synthetic regimes, not a calibrated market simulator.
    rng = np.random.default_rng(52 + list(PAIRS).index(pair))
    index = pd.date_range('2024-01-01', periods=count*2, freq='h', tz='UTC')
    index = index[index.dayofweek < 5][:count]
    trend = np.repeat(rng.normal(0,.00022, count//65+1),65)[:count]
    ret = trend + rng.normal(0,.00075,count)
    close = PAIRS[pair]*np.exp(np.cumsum(ret))
    op = np.r_[PAIRS[pair],close[:-1]]
    wick = rng.uniform(.0001,.00065,count)*close
    return validate(pd.DataFrame(dict(open=op,high=np.maximum(op,close)+wick,low=np.minimum(op,close)-wick,close=close),index=index))

def get_json(url, params):
    try:
        res = requests.get(url,params=params,timeout=(5,20))
        res.raise_for_status()
        return res.json()
    except (requests.RequestException, ValueError):
        # Never include request URL (API keys) in logs.
        raise FeedError('Provider request failed; check connectivity, credentials and plan.') from None

def market(pair, mode, count=1500):
    if pair not in PAIRS: raise FeedError('Unsupported pair.')
    if mode == 'demo': return demo(pair)
    if mode != 'connected': raise FeedError('Unsupported data mode.')
    key = os.getenv('TWELVE_DATA_API_KEY')
    if not key: raise FeedError('TWELVE_DATA_API_KEY is not configured.')
    body = get_json('https://api.twelvedata.com/time_series',dict(symbol=pair,interval='1h',timezone='UTC',outputsize=count,apikey=key))
    if not isinstance(body,dict) or not isinstance(body.get('values'),list): raise FeedError('Market provider did not return candles; check plan and quota.')
    try:
        df = pd.DataFrame(body['values']).set_index('datetime')
        df.index = pd.to_datetime(df.index,utc=True)
        df = df[df.index + pd.Timedelta(hours=1) <= pd.Timestamp(now())]
        return validate(df)
    except (KeyError, ValueError, TypeError): raise FeedError('Unexpected market payload.') from None

def fresh(df, at=None):
    age = (pd.Timestamp(at or now()) - (df.index[-1]+pd.Timedelta(hours=1))).total_seconds()
    return 0 <= age <= 5400

def news():
    key = os.getenv('ALPHA_VANTAGE_API_KEY')
    if not key: raise FeedError('ALPHA_VANTAGE_API_KEY is not configured.')
    body = get_json('https://www.alphavantage.co/query',dict(function='NEWS_SENTIMENT',topics='economy_monetary',limit=100,apikey=key))
    if not isinstance(body,dict) or not isinstance(body.get('feed'),list): raise FeedError('News provider did not return articles; check plan and quota.')
    result=[]; seen=set()
    for item in body['feed']:
        try:
            ts=datetime.strptime(item['time_published'],'%Y%m%dT%H%M%S').replace(tzinfo=timezone.utc)
            url=item.get('url','')
            if ts>now() or url in seen or not url.startswith(('https://','http://')): continue
            seen.add(url)
            scores={}
            for x in item.get('ticker_sentiment',[]):
                if x.get('ticker','').startswith('FOREX:'):
                    score=float(x['ticker_sentiment_score']); rel=float(x['relevance_score'])
                    if np.isfinite(score) and np.isfinite(rel) and -1<=score<=1 and 0<=rel<=1: scores[x['ticker'][6:]]=dict(score=score,relevance=rel)
            result.append(dict(time=ts.isoformat(),title=str(item['title'])[:400],url=url,source=str(item.get('source','')),scores=scores))
        except (KeyError,ValueError,TypeError): continue
    return sorted(result,key=lambda x:x['time'],reverse=True)

def news_context(articles,pair,at=None):
    at=at or now(); base,quote=pair.split('/'); recent=[]; weighted=[]; flags=[]
    terms=('rate decision','interest rate decision','nonfarm payroll','consumer price index','inflation report','emergency rate','fomc','central bank decision')
    for a in articles:
        age=(at-datetime.fromisoformat(a['time'])).total_seconds()/3600
        if not 0<=age<=24: continue
        recent.append(a)
        for c,sign in [(base,1),(quote,-1)]:
            s=a['scores'].get(c)
            if s and .2<=s['relevance']<=1 and -1<=s['score']<=1 and np.isfinite(s['score']) and np.isfinite(s['relevance']): weighted.append((sign*s['score'],s['relevance']*np.exp(-age/12)))
        if age<=3 and any(t in a['title'].lower() for t in terms): flags.append(a['title'])
    sentiment=sum(s*w for s,w in weighted)/sum(w for _,w in weighted) if weighted else None
    return dict(recent_count=len(recent),pair_sentiment=sentiment,flags=flags,articles=recent,available=bool(recent))

def calendar_flags(path, pair, at=None):
    if not path: return []
    at=at or now()
    try:
        d=pd.read_csv(path)
        required={'time_utc','currency','impact','event'}
        if not required.issubset(d.columns): raise ValueError()
        times=pd.to_datetime(d.time_utc,utc=True,errors='raise')
        mask=(abs(times-pd.Timestamp(at))<=pd.Timedelta(hours=1)) & d.currency.str.upper().isin(pair.split('/')) & d.impact.str.lower().eq('high')
        return d.loc[mask,'event'].astype(str).tolist()
    except (OSError,ValueError,AttributeError,TypeError): raise FeedError('Invalid economic calendar CSV.') from None

def latest_rate(pair, at=None):
    """Indicative provider rate, never a bid/ask or executable quote."""
    if pair not in PAIRS: raise FeedError('Unsupported pair.')
    key=os.getenv('TWELVE_DATA_API_KEY')
    if not key: raise FeedError('TWELVE_DATA_API_KEY is not configured.')
    body=get_json('https://api.twelvedata.com/exchange_rate',dict(symbol=pair,apikey=key))
    try:
        if body['symbol']!=pair: raise ValueError()
        price=float(body['rate']); ts=datetime.fromtimestamp(float(body['timestamp']),tz=timezone.utc); age=((at or now())-ts).total_seconds()
        if not np.isfinite(price) or price<=0 or age<0: raise ValueError()
    except (KeyError,ValueError,TypeError,OverflowError,OSError): raise FeedError('Invalid indicative-rate payload.') from None
    return dict(pair=pair,rate=price,time=ts.isoformat(),age_seconds=age,fresh=age<=180,source='Twelve Data indicative rate; not executable bid/ask')
