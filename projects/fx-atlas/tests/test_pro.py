import json
from datetime import datetime, timezone
import pandas as pd
import pytest
from fastapi.testclient import TestClient
from fx.data import demo, FeedError, latest_rate
from fx.model import features,research
from fx.intelligence import regimes, research_lab, committee,digest
from fx.execution import Policy
from fx.agent import Agent
from fx.macro import events
from fx.portfolio import snapshot
import server

AT=datetime(2026,12,15,12,tzinfo=timezone.utc)

def test_regime_no_lookahead():
    d=demo('EUR/USD'); a=regimes(features(d)); b=regimes(features(d.iloc[:500])); pd.testing.assert_series_equal(a.loc[b.index],b)

def test_arena_and_coverage():
    d=demo('EUR/USD'); x,oos,m=research(d); lab=research_lab(d,x,oos,Policy()); assert len(lab['arena'])==5; assert lab['arena'][-1]['return_pct']==0; assert lab['arena'][-1]['trade_count']==0; assert 0<=lab['forecast']['coverage']<=1; assert sum(v['n'] for v in lab['calibration'])==len(oos)

def test_committee_veto():
    x=features(demo('EUR/USD')); m=dict(signal=1,probability_up=.7,challenger_probability=.2); c=committee(x,m,{'flags':[]},{'regime':'high volatility'}); assert not c['eligible'] and len(c['reasons'])==2

def test_macro_provider_fixture(monkeypatch):
    monkeypatch.setenv('TRADING_ECONOMICS_API_KEY','fixture'); monkeypatch.setattr('fx.macro.get_json',lambda *a:[{'Country':'United States','Importance':3,'Date':'2026-12-15T12:30:00','Event':'CPI','DateSpan':'0','Actual':'2%','Forecast':'2.1%'},{'Country':'Euro Area','Importance':3,'Date':'2026-12-16T09:00:00','Event':'PMI','DateSpan':'0'}]); c=events('EUR/USD',AT); assert c['available'] and len(c['events'])==2 and c['flags']==['CPI']

def test_calendar_missing_and_expired(monkeypatch,tmp_path):
    monkeypatch.delenv('TRADING_ECONOMICS_API_KEY',raising=False); monkeypatch.delenv('FX_CALENDAR_CSV',raising=False)
    with pytest.raises(FeedError): events('EUR/USD',AT)
    p=tmp_path/'old.csv'; p.write_text('time_utc,currency,impact,event\n2024-01-01T12:00:00Z,USD,high,CPI\n'); monkeypatch.setenv('FX_CALENDAR_CSV',str(p))
    with pytest.raises(FeedError): events('EUR/USD',AT)

def test_rate_freshness(monkeypatch):
    monkeypatch.setenv('TWELVE_DATA_API_KEY','fixture'); monkeypatch.setattr('fx.data.get_json',lambda *a:dict(symbol='EUR/USD',rate='1.12',timestamp=AT.timestamp()-200)); q=latest_rate('EUR/USD',AT); assert q['rate']==1.12 and not q['fresh']
    monkeypatch.setattr('fx.data.get_json',lambda *a:dict(symbol='EUR/USD',rate='nan',timestamp=AT.timestamp()));
    with pytest.raises(FeedError): latest_rate('EUR/USD',AT)

def test_passport_and_portfolio(tmp_path,monkeypatch):
    agent=Agent(tmp_path/'db.sqlite'); monkeypatch.setattr(server,'agent',agent); client=TestClient(server.app); r=agent.scan('EUR/USD','demo'); p=r['passport']; assert digest(p['evidence'])==p['id']; assert len(p['evidence']['ohlc'])==1100; assert client.get('/api/passport/'+p['id']).json()['hash_verified']; assert client.get('/api/history').json()[0]['id']==p['id']; agent.scan('GBP/USD','demo'); v=snapshot(agent,'demo'); assert v['coverage']==2 and len(v['matrix'])==2 and v['aligned_hours']>=30; assert snapshot(agent,'connected')['coverage']==0

def test_missing_calendar_blocks_connected(tmp_path,monkeypatch):
    d=demo('EUR/USD'); d.index+=pd.Timestamp.now(tz='UTC').floor('h')-pd.Timedelta(hours=1)-d.index[-1]; a=Agent(tmp_path/'db.sqlite'); monkeypatch.setattr('fx.agent.market',lambda *a:d); monkeypatch.setattr(a,'context',lambda *a:dict(available=True,recent_count=1,flags=[],articles=[],note='fixture',pair_sentiment=None,calendar={'available':False})); r=a.scan('EUR/USD','connected',True); assert any('calendar unavailable' in reason for reason in r['reasons']) and r['paper']['pending'] is None
