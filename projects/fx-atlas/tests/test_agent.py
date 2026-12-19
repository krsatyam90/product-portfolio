from datetime import datetime, timezone
import pandas as pd
import pytest
from fx.data import demo, validate, fresh, FeedError, news_context, market
from fx.execution import Policy, initial, queue, step, summary
from fx.model import features, research
from fx.agent import Agent

P=Policy(); BAR={'open':1.1,'high':1.101,'low':1.099,'close':1.1}

def test_validate_and_freshness():
    d=demo('EUR/USD'); assert len(d)==1100; assert not fresh(d,datetime(2026,1,1,tzinfo=timezone.utc))
    assert fresh(d,d.index[-1]+pd.Timedelta(hours=1,minutes=5))
    broken=d.copy(); broken.iloc[0,1]=0
    with pytest.raises(FeedError): validate(broken)

def test_features_no_future_information():
    d=demo('EUR/USD'); a=features(d); b=features(d.iloc[:450]); pd.testing.assert_frame_equal(a.drop(columns='target').loc[b.index],b.drop(columns='target'))

def test_walk_forward_has_embargo():
    d=demo('EUR/USD'); x,oos,m=research(d); assert len(oos)>300; assert all(0<=v<=1 for v in oos.values()); assert all(f['train'] < x.index.get_loc(pd.Timestamp(f['start'])) for f in m['folds'])

def test_entry_next_bar_and_duplicates():
    s=initial(); step(s,'2024-01-01T01:00:00+00:00',BAR); queue(s,1,.001)
    assert s['position'] is None; step(s,'2024-01-01T02:00:00+00:00',BAR); assert s['position']['entry_time'].endswith('02:00:00+00:00'); assert s['position']['entry']>BAR['open']; assert s['position']['units']*s['position']['entry']<=P.capital*P.max_notional
    with pytest.raises(ValueError): step(s,'2024-01-01T02:00:00+00:00',BAR)

def test_ambiguous_bar_is_stop():
    s=initial(); queue(s,1,.001); step(s,'2024-01-01T01:00:00+00:00',dict(open=1.1,high=1.12,low=1.08,close=1.1)); assert s['trades'][-1]['reason']=='stop'; assert s['cash']<P.capital

def test_gap_stop_and_cost():
    s=initial(); queue(s,1,.001); step(s,'2024-01-01T01:00:00+00:00',BAR); step(s,'2024-01-01T02:00:00+00:00',dict(open=1.08,high=1.081,low=1.079,close=1.08)); t=s['trades'][-1]; assert t['reason']=='gap_stop'; assert t['exit']<1.08; assert t['pnl']<0

def test_risk_halt_and_pause():
    s=initial(); s['cash']=9300; queue(s,1,.001); step(s,'2024-01-01T01:00:00+00:00',BAR); assert s['halt'] and s['position'] is None
    s=initial(); s['paused']=True; queue(s,1,.001); assert s['pending'] is None

def test_news_flags():
    at=datetime(2024,1,1,12,tzinfo=timezone.utc); a=dict(time='2024-01-01T11:00:00+00:00',title='FOMC rate decision',scores={'USD':{'score':.4,'relevance':.8}},url='https://example.com',source='fixture'); c=news_context([a],'EUR/USD',at); assert c['flags'] and c['pair_sentiment']==pytest.approx(-.4)

def test_missing_key(monkeypatch):
    monkeypatch.delenv('TWELVE_DATA_API_KEY',raising=False)
    with pytest.raises(FeedError,match='not configured'): market('EUR/USD','connected')

def test_agent_persistence(tmp_path):
    p=tmp_path/'db.sqlite'; a=Agent(p); r=a.scan('EUR/USD','demo',True); assert r['paper']['last']; b=Agent(p); s=b.scan('EUR/USD','demo',True); assert 'Already processed' in s['notes'][0]; assert s['paper']['curve']==r['paper']['curve']; b.pause('EUR/USD','demo',True); assert a.scan('EUR/USD')['paper']['summary']['paused']

def test_stale_connected_no_paper(monkeypatch,tmp_path):
    monkeypatch.setattr('fx.agent.market',lambda *args:demo('EUR/USD')); a=Agent(tmp_path/'db.sqlite'); monkeypatch.setattr(a,'context',lambda *args:dict(available=True,flags=[],articles=[],note='fixture',pair_sentiment=None,recent_count=1)); r=a.scan('EUR/USD','connected',True); assert r['decision']=='BLOCKED'; assert r['paper']['last'] is None

def test_connected_incremental_and_news_gate(monkeypatch,tmp_path):
    d=demo('EUR/USD'); base=d.index[-1]; shift=pd.Timestamp.now(tz='UTC').floor('h')-pd.Timedelta(hours=1)-base; d.index=d.index+shift; a=Agent(tmp_path/'db.sqlite'); monkeypatch.setattr('fx.agent.market',lambda *args:d); monkeypatch.setattr(a,'context',lambda *args:dict(available=False,flags=[],articles=[],note='fixture',pair_sentiment=None,recent_count=0)); r=a.scan('EUR/USD','connected',True); assert r['decision']=='BLOCKED' and r['paper']['pending'] is None
