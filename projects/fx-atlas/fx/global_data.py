"""Read-only macro and cross-asset feeds. Revised macro data is not a backtest input."""
import os
import numpy as np
import pandas as pd
from .data import get_json, FeedError, now

SERIES={'DFF':'US effective federal funds rate','DGS10':'US 10-year Treasury yield','CPIAUCSL':'US consumer price index','UNRATE':'US unemployment rate','GDP':'US nominal GDP','DCOILWTICO':'WTI crude oil','SP500':'S&P 500','DEXUSEU':'USD per euro','DEXUSUK':'USD per pound','DEXUSAL':'USD per Australian dollar','DEXUSNZ':'USD per New Zealand dollar','ECBDFR':'ECB deposit facility rate'}

def macro_snapshot():
    key=os.getenv('FRED_API_KEY'); rows=[]
    if not key: raise FeedError('FRED_API_KEY is not configured.')
    for series,label in SERIES.items():
        try:
            b=get_json('https://api.stlouisfed.org/fred/series/observations',dict(series_id=series,api_key=key,file_type='json',sort_order='desc',limit=20))
            valid=[(x['date'],float(x['value'])) for x in b.get('observations',[]) if x.get('value') not in (None,'.')]; valid=[x for x in valid if np.isfinite(x[1])]
            if not valid: raise ValueError()
            rows.append(dict(series=series,label=label,date=valid[0][0],value=valid[0][1],previous=valid[1][1] if len(valid)>1 else None,source='https://fred.stlouisfed.org/series/'+series))
        except (FeedError,ValueError,KeyError,TypeError,AttributeError): rows.append(dict(series=series,label=label,error='Unavailable or not entitled'))
    return dict(fetched=now().isoformat(),series=rows,note='Latest available observations, not streaming; frequency, publication lag and revisions vary. Context only.')

def cross_asset():
    key=os.getenv('TWELVE_DATA_API_KEY'); rows=[]; returns={}
    if not key: raise FeedError('TWELVE_DATA_API_KEY is not configured.')
    for symbol in ('EUR/USD','GBP/USD','AUD/USD','NZD/USD','XAU/USD','XAG/USD','SPY','USO','TLT'):
        try:
            b=get_json('https://api.twelvedata.com/time_series',dict(symbol=symbol,interval='1day',outputsize=90,apikey=key))
            d=pd.DataFrame(b['values']); v=pd.Series(pd.to_numeric(d.close).to_numpy(),index=pd.to_datetime(d.datetime)).sort_index(); v=v[~v.index.duplicated()]; v=v[(v>0)&np.isfinite(v)]; v=v[v.index.date<now().date()];
            if len(v)<20: raise ValueError()
            returns[symbol]=v.pct_change(); rows.append(dict(symbol=symbol,asof=str(v.index[-1].date()),close=float(v.iloc[-1]),status='available'))
        except (FeedError,ValueError,KeyError,TypeError,AttributeError): rows.append(dict(symbol=symbol,status='unavailable'))
    d=pd.DataFrame(returns); counts={}; corr={}
    for a in d:
        counts[a]={}; corr[a]={}
        for b in d:
            x=d[[a,b]].dropna(); counts[a][b]=len(x); v=d[a].corr(d[b]) if len(x)>=20 else np.nan; corr[a][b]=float(v) if np.isfinite(v) else None
    return dict(assets=rows,correlations=corr,overlap=counts,note='Daily closes; ETFs are proxies, not spot oil/bond/index. Different trading sessions and holidays make comparisons approximate.')
