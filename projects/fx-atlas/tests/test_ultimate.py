import json,time
import numpy as np
import pandas as pd
from fastapi.testclient import TestClient
import server
from fx.agent import Agent
from fx.data import demo
from fx.execution import Policy,initial
from fx.ultimate_risk import gate,empirical
from fx.quant import benchmark
from fx.ticks import parse,stats,db
from fx import global_data

def test_quant():
    r=benchmark(demo('EUR/USD')); assert r['test']>200 and len(r['models'])==3 and r['interval']['n']>100
    assert 0<=r['interval']['coverage']<=1 and len(r['arena'])==5

def test_aggregate(tmp_path):
    a=Agent(tmp_path/'a.db'); p=Policy(); s=initial(p); s['pending']={'side':1,'atr':.001}
    with a.db() as c:
        for pair in ('GBP/USD','AUD/USD'): c.execute('INSERT INTO books VALUES(?,?)',('demo:'+pair,json.dumps(s)))
        assert not gate(c,'demo','demo:EUR/USD',s,p)['ok']
        assert gate(c,'connected','connected:EUR/USD',s,p)['ok']

def test_tail():
    d=pd.DataFrame({'EUR/USD':np.random.default_rng(42).normal(0,.001,200)}); r=empirical(d,{'EUR/USD':5000}); assert r['available'] and r['historical_cvar95']>=r['historical_var95'] and r['bootstrap_24h_cvar95']>=r['bootstrap_24h_var95']
    assert not empirical(d.head(2),{'EUR/USD':5000})['available']

def test_tick(tmp_path):
    t=time.time(); row=parse({'event':'price','symbol':'EUR/USD','timestamp':t,'price':1.1}); assert row[-2:]==(None,None)
    assert parse({'event':'price','symbol':'EUR/USD','timestamp':t+100,'price':1}) is None
    path=tmp_path/'ticks.db'
    with db(path) as c: c.execute('INSERT INTO ticks VALUES(?,?,?,?,?)',row)
    r=stats(path,'EUR/USD'); assert r['count']==1 and r['median_spread_pips'] is None

def test_macro_missing_and_mock(monkeypatch):
    monkeypatch.setenv('FRED_API_KEY','test'); monkeypatch.setattr(global_data,'get_json',lambda *a,**k:{'observations':[{'date':'2026-01-01','value':'3.1'},{'date':'2025-12-01','value':'.'}]})
    r=global_data.macro_snapshot(); assert len(r['series'])==12 and r['series'][0]['value']==3.1

def test_new_api(tmp_path,monkeypatch):
    monkeypatch.setattr(server,'agent',Agent(tmp_path/'a.db')); monkeypatch.setenv('FX_TICK_DB',str(tmp_path/'ticks.db')); c=TestClient(server.app)
    assert c.post('/api/ultimate/ask',json={'question':'risk'}).status_code==422
    r=c.post('/api/scan',json={}).json(); assert 'aggregate_risk' in r
    a=c.post('/api/ultimate/ask',json={'question':'decision risk'}).json(); assert a['evidence'] and not a['generated']
    e=c.post('/api/ultimate/experiment',json={}).json(); assert len(e['models'])==3
    assert c.post('/api/ultimate/review/'+e['id'],json={'decision':'reviewed'}).json()['review']=='reviewed'
    assert c.get('/api/ultimate/experiments').json()[0]['review']=='reviewed'
    assert c.get('/api/ultimate/replay/'+r['passport']['id']).json()['available']==False
    assert c.get('/api/ultimate/ticks').json()['count']==0
    assert 'fx_experiments 1' in c.get('/metrics').text

def test_validation(tmp_path,monkeypatch):
    monkeypatch.setattr(server,'agent',Agent(tmp_path/'v.db')); c=TestClient(server.app)
    c.post('/api/scan',json={}); r=c.get('/api/ultimate/validation').json(); assert r['rows'][0]['verified_passports']==1 and r['rows'][0]['unique_candles']==1
    assert c.get('/api/ultimate/validation?mode=connected').json()['rows'][0]['unique_candles']==0
